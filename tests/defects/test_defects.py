"""Planted defects on the pilot: the result checks must catch each one (rule R5).

PLAN.md section 13.3 (gate of real-2) names four. Each is planted as the
real case (lessons 9 and 16): in the ARS example or the binding the kit
pins, run by the real engines on the ADaM datasets the kit builds, and
judged by the functions the gate itself calls (`build.judge` for P2 with
the kit's exceptions, `results.agreement` for rule R11).

    D1-arms      the low dose and the high dose group exchange their conditions
                 (E3); and the values of the two arms are exchanged in one
                 analysis only, the case of E3 as it happened
    D2-set       the analysis set reads another population flag
    D3-quantile  the quantile definition is R's default, not SAS's (E4)
    D4-subset    an analysis loses its data subset
    D5-engines   each of the four planted in the R engine's input alone: the
                 two engines must be seen to disagree
    D6-proofs    proofs that prove nothing, planted in the kit's exceptions:
                 each passed the check of real-2 and must fail (review of
                 real-2, finding F2)
    D7-display   the grid of the adverse event summary against the formatted
                 values of the example: defects planted in the layout, in
                 the results and in the grid file (real-3a)
    D8-trace     the trace of its cells: the shows edges against the grid
                 builder, the reads edges against the engine, and gaps
                 planted in the graph files (real-3a)
    D9-efficacy  Tables 14-3.01, 14-3.03 and 14-3.05 against the CSR (real-5a)
    D10-trace-model  the reads edges of the model-based analyses (real-5a)
    D11-efficacy-5b  Tables 14-3.11 and 14-3.13 against the CSR: the mixed
                 model, the CMH test, the categories, the proofs and the
                 decision records (real-5b)
    D12-cmh-engines  the CMH test planted in the R engine's input alone: the
                 two engines must be seen to disagree (rule R11, real-5b)
    D13-review   the review page and the acceptance of issue #31: a cell
                 without a panel, a script, a handler, a link that leaves the
                 page, a judged edge drawn as proven, an unseparated decision
                 drawn as proven, a decision or a catalog entry left off the
                 sheet of the page, the record of an upstream column left off
                 the panels, no SDTM column named in the panels, a broken path
                 to SDTM in the graph files, an entry of `formats` that is no
                 difference, and one under a misspelt result set (ADR-022)
    D14-vital-signs  the two grids of the vital signs (real-3): in their
                 layouts, the observed value and the change exchanged between
                 their columns, the change shown at baseline, the minimum and
                 the maximum under another pattern, the median above the mean,
                 a visit left out, two parts of a cell or two statistics
                 exchanged, the changes above the observed values, labels of
                 two parameters exchanged; in the exceptions, the proofs of
                 the medians at a half; the rounding rule half_even; judged by
                 the formatted values, the table shells, the layout and the
                 counts of the gate
    D15-texts    the titles, the column labels, the population line and the
                 footnotes of the five outputs against the CSR (issue #43,
                 ADR-032): in our event, a footnote that names another method,
                 another analysis set or another number, one that names a set
                 after a colon or a method in the possessive, a number without
                 the sign the CSR's has or with a minus where the CSR's has
                 "+/-", a qualifier of a set apart from its name, a bound in
                 words, a bound around another side of its number ("4 or
                 more" against "more than 4"), a qualifier of a set and other
                 words with no other fact, a footnote left out,
                 another word in a title, another analysis set behind the
                 cells, a dose in a column label; in the reference, another
                 population line, another method in a footnote, a dose in a
                 column label; in the exceptions, the one entry of `texts`
                 left out, for another text, for another decision, of another
                 class, without the cells its proof rests on, and an entry
                 for a text that does not differ
    D16-completeness  the parsed grid of each page of the CSR's reference
                 tables, read as the check reads it, against the words of its
                 page (issue #43): a column, a line, a footnote, the
                 population line and the source line dropped from the grid,
                 a title read twice, each where it changes the grid
    D17-references  the reference records and the sign-offs of the
                 outputs with a reference, each read as the check reads it
                 (issue #39, ADR-032): a cell of a parsed grid
                 changed, another parser, another poppler and another source
                 behind the same grid, a record left out; a sign-off of
                 another grid, by a person's name, for no reference, and an
                 earlier line of the file changed or removed in a checkout
                 with history
    D18-unconfirmed  the unconfirmed decisions the build lists in its manifest
                 (ADR-030, decisions 1 and 7: 141 records, real-4's 50
                 and real-5's 16 among them, and 1 provisional rule)
                 against the pinned list: a decision added, and one
                 that gained a confirmed review, each named (catalog-4d2;
                 base, 2026-12-20)

Every case first shows that the unchanged inputs pass. A defect that the
pilot data cannot show is reported as such, not counted as caught: on these
data the safety set and the intent-to-treat set hold the same 254 subjects,
so exchanging them changes no result (D2 says so and uses the
efficacy-evaluable flag for the defect that must be caught).

These tests need `specfirst fetch`, the engine and R, and carry the marker
`evidence`. Without them they are skipped, except under SPECFIRST_STRICT=1
(set by the gate), where they fail.
"""

from __future__ import annotations

import copy
import html
import json
import os
import re
import shutil
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import pytest
import r_engine
import yaml

from specfirst import kit as kits
from specfirst.compile import unconfirmed
from specfirst.machine import (
    ard,
    ars,
    build,
    graph,
    grid,
    kitexceptions,
    methods,
    registry,
    rengine,
    results,
)
from specfirst.machine import layout as layouts
from specfirst.paths import cache_dir, repo_root

pytestmark = pytest.mark.evidence

KIT = "cdiscpilot01"
TREATMENT, LOW, HIGH = "AnlsGrouping_01_Trt", "AnlsGrouping_01_Trt_2", "AnlsGrouping_01_Trt_3"
SAFETY, ITT = "AnalysisSet_02_SAF", "AnalysisSet_01_ITT"
OVERVIEW = "An07_01_TEAE_Summ_ByTrt"
# D1, the exchange in one analysis: counts, a continuous summary, events, vital signs,
# and the analysis in which the reference itself has the two arms exchanged.
ETHNICITY = "An03_04_Ethnic_Summ_ByTrt"
ONE_ANALYSIS = ("An03_03_Sex_Summ_ByTrt", "An03_01_Age_Summ_ByTrt", "An07_03_SerTEAE_Summ_ByTrt",
                "An08_01_Obs_Summ_ByTrt", ETHNICITY)
# D6: results of the kit's exceptions file, by what their entry proves.
_SUMMARY = "Mth02_ContVar_Summ_ByGrp"
ETHNIC_N_LOW = (f"ard:{ETHNICITY}/Mth01_CatVar_Summ_ByGrp_1_n/AnlsGrouping_01_Trt_2/"
                "AnlsGrouping_05_Ethnic_1")
AGE_Q1_HIGH = f"ard:An03_01_Age_Summ_ByTrt/{_SUMMARY}_5_Q1/AnlsGrouping_01_Trt_3"
HEIGHT_MEAN_HIGH = f"ard:An03_06_Height_Summ_ByTrt/{_SUMMARY}_2_Mean/AnlsGrouping_01_Trt_3"
HEIGHT_MEDIAN_LOW = f"ard:An03_06_Height_Summ_ByTrt/{_SUMMARY}_4_Median/AnlsGrouping_01_Trt_2"
NO_P_VALUE = ("ard:An07_10_SocPt_Comp_ByTrt_PlacLow/Mth03_CatVar_Comp_FishEx_1_pval/*/"
              "=VASCULAR%20DISORDERS/=WOUND%20HAEMORRHAGE")


# D18: the decisions of the pilot nobody confirmed, as its build lists them in the manifest
# (`unconfirmed`), each "<id> (<unit>)" or "rule <id>" for a provisional rule of the house
# whose columns the build writes: the 75 records of safety.jsonl and efficacy.jsonl over
# catalog@4 (ADR-030, decision 7, option A for the pilot), the 50 of real-4's four files
# (csr-real-4a.jsonl to csr-real-4d.jsonl: 15, 13, 9 and 13; all custom:, none with a
# review), the 16 of real-5 (csr-real-5c.jsonl and csr-real-5d.jsonl, 8 each) and
# adae.population-flags. A record that gains a confirmed review, or a new record or rule
# nobody confirmed, changes this list on purpose.
PILOT_UNCONFIRMED = (
    "ae.related.values (mod-ae-emergence)",
    "ae.start.imputation (mod-ae-emergence)",
    "ae.teae.end (mod-ae-emergence)",
    "ae.teae.no_start (mod-ae-emergence)",
    "ae.teae.start (mod-ae-emergence)",
    "bds.timepoint.handling (mod-bds-visits)",
    "custom:advs-baseline-visit (mod-bds-visits)",
    "custom:advs-eot-last-visit (mod-bds-visits)",
    "custom:advs-nominal-visits (mod-bds-visits)",
    "custom:cm-concomitant-records (tfl-cm-class-ingredient)",
    "custom:demog-age-display (tfl-demographics)",
    "custom:demog-baseline-visits (mod-demographics)",
    "custom:demog-decimals (tfl-demographics)",
    "custom:eff-analysis-set (tfl-efficacy-ancova)",
    "custom:eff-baseline-rows (tfl-efficacy-ancova)",
    "custom:eff-cibic-categories (tfl-efficacy-categorical)",
    "custom:eff-cibic-display (tfl-efficacy-categorical)",
    "custom:eff-cibic-records (mod-bds-visits)",
    "custom:eff-cmh (tfl-efficacy-categorical)",
    "custom:eff-display-decimals (tfl-efficacy-ancova)",
    "custom:eff-dose-response (tfl-efficacy-ancova)",
    "custom:eff-lsmeans-weights (tfl-efficacy-ancova)",
    "custom:eff-mmrm-covariance (tfl-efficacy-ancova)",
    "custom:eff-mmrm-df (tfl-efficacy-ancova)",
    "custom:eff-mmrm-display (tfl-efficacy-ancova)",
    "custom:eff-mmrm-records (mod-bds-visits)",
    "custom:eff-mmrm-terms (tfl-efficacy-ancova)",
    "custom:eff-mmrm-visit (tfl-efficacy-ancova)",
    "custom:eff-model-terms (tfl-efficacy-ancova)",
    "custom:eff-pairwise (tfl-efficacy-ancova)",
    "custom:eff-visit-record (mod-bds-visits)",
    "custom:r4b-ae-cells (tfl-ae-soc-pt)",
    "custom:r4b-ae-fisher (tfl-ae-soc-pt)",
    "custom:r4b-ae-percent (tfl-ae-soc-pt)",
    "custom:r4b-ae-records (tfl-ae-soc-pt)",
    "custom:r4b-ae-sort (tfl-ae-soc-pt)",
    "custom:r4b-cm-percent (tfl-cm-class-ingredient)",
    "custom:r4b-cm-population (tfl-cm-class-ingredient)",
    "custom:r4b-cm-sort (tfl-cm-class-ingredient)",
    "custom:r4b-cm-texts (tfl-cm-class-ingredient)",
    "custom:r4b-footnotes (tfl-ae-soc-pt)",
    "custom:r4b-label-truncation (tfl-ae-soc-pt)",
    "custom:r4b-pvalue-display (tfl-ae-soc-pt)",
    "custom:r4c-adas-baseline (tfl-efficacy-by-visit)",
    "custom:r4c-adas-display (tfl-efficacy-by-visit)",
    "custom:r4c-adas-records (tfl-efficacy-by-visit)",
    "custom:r4c-adas-visits (tfl-efficacy-by-visit)",
    "custom:r4c-footnotes (tfl-vitals-by-visit)",
    "custom:r4c-vs-display (tfl-vitals-by-visit)",
    "custom:r4c-vs-eot (mod-bds-visits)",
    "custom:r4c-vs-records (tfl-vitals-by-visit)",
    "custom:r4c-wt-records (tfl-vitals-by-visit)",
    "custom:r4d-freq-display (tfl-lab)",
    "custom:r4d-freq-normal (tfl-lab)",
    "custom:r4d-freq-previous (tfl-lab)",
    "custom:r4d-freq-test (tfl-lab)",
    "custom:r4d-lab-baseline (tfl-lab)",
    "custom:r4d-lab-display (tfl-lab)",
    "custom:r4d-lab-end (tfl-lab)",
    "custom:r4d-lab-order (tfl-lab)",
    "custom:r4d-lab-records (tfl-lab)",
    "custom:r4d-lab-shift (tfl-lab)",
    "custom:r4d-lab-texts (tfl-lab)",
    "custom:r4d-lab-visits (tfl-lab)",
    "custom:r4d-shift-display (tfl-lab)",
    "custom:r5c-cibic-model (tfl-efficacy-ancova)",
    "custom:r5c-completers (tfl-efficacy-ancova)",
    "custom:r5c-completers-baseline (tfl-efficacy-ancova)",
    "custom:r5c-npi-baseline (tfl-efficacy-ancova)",
    "custom:r5c-npi-mean (mod-bds-visits)",
    "custom:r5c-npi-model (tfl-efficacy-ancova)",
    "custom:r5c-sex (tfl-efficacy-ancova)",
    "custom:r5c-texts (tfl-efficacy-ancova)",
    "custom:r5d-cmh (tfl-lab)",
    "custom:r5d-display (tfl-lab)",
    "custom:r5d-hy-baseline (tfl-lab)",
    "custom:r5d-hy-cmh (tfl-lab)",
    "custom:r5d-hy-criteria (tfl-lab)",
    "custom:r5d-hy-record (tfl-lab)",
    "custom:r5d-shift-record (tfl-lab)",
    "custom:r5d-texts (tfl-lab)",
    "custom:real4a-bmi-group (tfl-csr-demographics)",
    "custom:real4a-demog-rows (tfl-csr-demographics)",
    "custom:real4a-demog-tests (tfl-csr-demographics)",
    "custom:real4a-display (tfl-csr-demographics)",
    "custom:real4a-eos-display (tfl-disposition)",
    "custom:real4a-eos-status (tfl-disposition)",
    "custom:real4a-eos-tests (tfl-disposition)",
    "custom:real4a-exposure (tfl-exposure)",
    "custom:real4a-footnotes (tfl-disposition)",
    "custom:real4a-mmse-test (tfl-csr-demographics)",
    "custom:real4a-origin (tfl-csr-demographics)",
    "custom:real4a-populations (tfl-populations)",
    "custom:real4a-pvalue-row (tfl-csr-demographics)",
    "custom:real4a-reason-terms (tfl-disposition)",
    "custom:real4a-sites (tfl-subjects-by-site)",
    "custom:socpt-fisher (tfl-ae-soc-pt)",
    "custom:socpt-pvalue-format (tfl-ae-soc-pt)",
    "date.studyday.origin (mod-treatment)",
    "demo.age.groups (mod-demographics)",
    "demo.bmi.rule (mod-demographics)",
    "demo.race.pooling (mod-demographics)",
    "disp.status.record (mod-populations)",
    "pop.adsl.subjects (mod-populations)",
    "pop.efficacy.rule (mod-populations)",
    "pop.randomized.rule (mod-populations)",
    "pop.safety.grouping (mod-populations)",
    "pop.safety.rule (mod-populations)",
    "tfl.ae.socpt.counts (tfl-ae-soc-pt)",
    "tfl.ae.socpt.sort (tfl-ae-soc-pt)",
    "tfl.ae.socpt.threshold (tfl-ae-soc-pt)",
    "tfl.ae.summary.rows (tfl-ae-summary)",
    "tfl.columns.arms (tfl-ae-soc-pt)",
    "tfl.columns.arms (tfl-ae-summary)",
    "tfl.columns.arms (tfl-demographics)",
    "tfl.columns.total (tfl-ae-soc-pt)",
    "tfl.columns.total (tfl-ae-summary)",
    "tfl.columns.total (tfl-demographics)",
    "tfl.demog.rows (tfl-demographics)",
    "tfl.demog.stats (tfl-demographics)",
    "tfl.denominator (tfl-demographics)",
    "tfl.output.include (tfl-ae-soc-pt)",
    "tfl.output.include (tfl-ae-summary)",
    "tfl.output.include (tfl-demographics)",
    "tfl.percent.format (tfl-ae-soc-pt)",
    "tfl.percent.format (tfl-ae-summary)",
    "tfl.percent.format (tfl-demographics)",
    "tfl.population (tfl-ae-soc-pt)",
    "tfl.population (tfl-ae-summary)",
    "tfl.population (tfl-demographics)",
    "tfl.pvalue.format (tfl-demographics)",
    "tfl.quantile.definition (tfl-demographics)",
    "tfl.rounding.rule (tfl-ae-soc-pt)",
    "tfl.rounding.rule (tfl-ae-summary)",
    "tfl.rounding.rule (tfl-demographics)",
    "tfl.tests.include (tfl-demographics)",
    "trt.actual.source (mod-treatment)",
    "trt.date.imputation (mod-treatment)",
    "trt.end.source (mod-treatment)",
    "trt.planned.source (mod-treatment)",
    "trt.start.source (mod-treatment)",
    "rule adae.population-flags",
)


class Missing(RuntimeError):
    """The fetch cache, the engine or R is not there."""


@dataclass
class Pilot:
    root: Path
    folder: Path  # a build of the kit, made for these tests
    spec: kits.ResultSet
    entries: list[dict]  # the kit's exceptions for the result set
    reference: ars.Event  # the example as pinned: its embedded results are the reference
    registry: registry.Registry
    gold: results.Rows  # what the Python engine gives on the unchanged inputs
    evidence: results.Evidence | None = None  # what a proof may ask for; made once

    def data(self) -> dict:
        return copy.deepcopy(self.reference.data)

    def python(self, data: dict | None = None, binding: dict | None = None) -> results.Rows:
        """The Python engine on a changed reporting event or binding, and the built ADaM."""
        event = self.reference if data is None else ars.index(data)
        assert event.problems == []
        bound = ars.bind(event, self.registry, self.spec.binding if binding is None else binding)
        tables = ard.load_tables(self.folder / build.ADAM,
                                 ars.columns(event, self.spec.subject_key))
        return results.by_id(ard.run(event, self.registry, bound, tables, self.spec.subject_key))

    def r(self, work: Path, data: dict | None = None, binding: dict | None = None) -> results.Rows:
        """The R engine on a changed reporting event or binding, and the built ADaM."""
        event = self.reference if data is None else ars.index(data)
        bound = ars.bind(event, self.registry, self.spec.binding if binding is None else binding)
        tables = ard.load_tables(self.folder / build.ADAM,
                                 ars.columns(event, self.spec.subject_key))
        work.mkdir(parents=True, exist_ok=True)
        path = work / "event.json"
        path.write_text(json.dumps(event.data), encoding="ascii")
        rows, meta, _ = rengine.run(self.root, work, path, registry.json_path(self.root), bound,
                                    tables, self.spec.subject_key)
        assert rengine.data_problems(meta, tables) == []
        return results.by_id(rows)

    def judge(self, rows: results.Rows,
              entries: list[dict] | None = None) -> tuple[bool, results.Comparison, list[str]]:
        """P2 for results, as the gate judges it: against the pinned example and its exceptions."""
        lines: list[str] = []
        if self.evidence is None:
            self.evidence = build.proof_evidence(self.root, self.folder, self.spec)
        ok, comparison = build.judge(
            "planted", self.reference, self.registry, rows,
            self.entries if entries is None else entries, self.evidence, lines.append)
        return ok, comparison, lines


@pytest.fixture(scope="session")
def pilot(tmp_path_factory) -> Pilot:
    root = repo_root()
    try:
        if not (cache_dir(root) / "p7" / ".git").exists() or not (
                cache_dir(root) / "ars" / ".git").exists():
            raise Missing("not in the fetch cache: p7 or ars; run `specfirst fetch`")
        try:
            import yamaa  # noqa: F401
        except ImportError as error:
            raise Missing(f"yamaa is not installed: {error}") from error
        if r_engine.missing() is not None:
            raise Missing(r_engine.missing())
    except Missing as error:
        if os.environ.get("SPECFIRST_STRICT") == "1":
            pytest.fail(str(error))
        pytest.skip(str(error))
    folder = tmp_path_factory.mktemp("defects") / KIT
    said: list[str] = []
    # Over catalog@4 the pilot's records are proposed (ADR-030, decision 7).
    assert build.build(root, KIT, into=folder, out=said.append,
                       allow_proposed=True) == 0, "\n".join(said)
    kit = kits.load_kit(root, KIT)
    spec = kit.results[0]
    inputs = build.result_inputs(root, folder, spec)
    entries = kitexceptions.results_entries(folder, kit.exceptions)[spec.id]
    gold = results.by_id(ard.run(inputs.event, inputs.registry, inputs.binding, inputs.tables,
                                 spec.subject_key))
    return Pilot(root, folder, spec, entries, inputs.event, inputs.registry, gold)


def control(pilot: Pilot) -> list[str]:
    """The unchanged inputs pass: otherwise a failing check would prove nothing."""
    ok, comparison, lines = pilot.judge(pilot.gold)
    print(f"unchanged: {comparison.reproduced} of {comparison.total} reproduced, "
          f"{len(comparison.open)} explained, check passes: {ok}")
    return [] if ok else ["the unchanged inputs do not pass the check", *lines[-5:]]


def changed(pilot: Pilot, rows: results.Rows) -> list[str]:
    """The IDs whose value is not the gold value."""
    return sorted(key for key in set(rows) | set(pilot.gold)
                  if key not in rows or key not in pilot.gold
                  or not results.same(rows[key]["raw_value"], pilot.gold[key]["raw_value"]))


def exchanged_in(rows: results.Rows, analysis_id: str) -> results.Rows:
    """The rows with the values of the low and the high dose arm exchanged in one analysis."""
    found = {key: dict(row) for key, row in rows.items()}
    for key, row in rows.items():
        parts = key.split("/")
        if row["analysis_id"] == analysis_id and LOW in parts:
            other = "/".join(HIGH if part == LOW else part for part in parts)
            assert other in rows, f"{key} has no result in the high dose arm"
            found[key]["raw_value"], found[other]["raw_value"] = (
                rows[other]["raw_value"], row["raw_value"])
    return found


def exchange_arms(data: dict) -> dict:
    grouping = next(g for g in data["analysisGroupings"] if g["id"] == TREATMENT)
    low, high = (next(g for g in grouping["groups"] if g["id"] == key) for key in (LOW, HIGH))
    low["condition"], high["condition"] = high["condition"], low["condition"]
    return data


def other_flag(data: dict) -> dict:
    chosen = next(s for s in data["analysisSets"] if s["id"] == SAFETY)
    assert chosen["condition"]["variable"] == "SAFFL"
    chosen["condition"]["variable"] = "EFFFL"
    return data


def r_definition(pilot: Pilot) -> dict:
    binding = copy.deepcopy(pilot.spec.binding)
    binding["options"]["summary.continuous"]["quantile_definition"] = "r7"
    return binding


def without_subset(data: dict, analysis_id: str) -> dict:
    analysis = next(a for a in data["analyses"] if a["id"] == analysis_id)
    del analysis["dataSubsetId"]
    return data


def d1_arms(pilot: Pilot, tmp_path) -> list[str]:
    problems = control(pilot)
    rows = pilot.python(exchange_arms(pilot.data()))
    ok, comparison, lines = pilot.judge(rows)
    hints = results.exchanged(pilot.reference, comparison, rows)
    unlisted = [line for line in lines if "a difference with no class" in line]
    print(f"low and high dose exchanged: check passes: {ok}; {comparison.reproduced} of "
          f"{comparison.total} reproduced; {len(comparison.differing)} other values, of which "
          f"{hints[TREATMENT]} are our value of the other arm")
    if ok:
        problems.append("exchanged arms pass the check")
    if hints[TREATMENT] < 0.9 * len(comparison.differing) or len(comparison.differing) < 1000:
        problems.append(f"the differences are not attributed to the treatment grouping: {hints}")
    if not unlisted:
        problems.append("no difference without a class is reported")
    # The 22 exchanged values of E3 are what the reference has: with our arms
    # exchanged too, they agree, and the check says that their entries are stale.
    reproduced_now = [entry["result"] for entry in pilot.entries
                      if entry["proof"]["kind"] == "value_of_other_result"
                      and entry["result"] not in comparison.open]
    print(f"entries with the proof value_of_other_result that are reproduced now: "
          f"{len(reproduced_now)} of 22")
    if len(reproduced_now) != 22:
        problems.append(f"{len(reproduced_now)} of the 22 exchanged results agree, expected 22")
    # The case of E3 as it happened: the two arms exchanged in one analysis only
    # (review of real-2, finding F11). In the analysis of ethnicity the exchange is
    # the reference's own error, so there the entries of the kit become stale.
    for analysis_id in ONE_ANALYSIS:
        rows = exchanged_in(pilot.gold, analysis_id)
        moved = changed(pilot, rows)
        ok, comparison, lines = pilot.judge(rows)
        unexplained = [line for line in lines if line.startswith("  unexplained:")]
        stale = sum("listed as an exception, but it is reproduced" in line for line in unexplained)
        _, disagreements = results.agreement(pilot.gold, rows)
        print(f"low and high dose exchanged in {analysis_id} only: {len(moved)} values change; "
              f"check passes: {ok}; unexplained {len(unexplained)}, of which stale entries "
              f"{stale}; against the other engine {len(disagreements)} disagree")
        if not moved:
            problems.append(f"{analysis_id}: exchanging the arms changes nothing; use another")
        if ok or not unexplained:
            problems.append(f"{analysis_id}: arms exchanged in this analysis alone pass the check")
        if len(disagreements) != len(moved):
            problems.append(f"{analysis_id}: {len(moved)} values change, the engines are said "
                            f"to disagree on {len(disagreements)}")
        if analysis_id == ETHNICITY and stale != 8:
            problems.append(f"{analysis_id}: {stale} stale entries; the kit has 8 entries for "
                            "the values the reference has exchanged there")
    return problems


def d2_set(pilot: Pilot, tmp_path) -> list[str]:
    problems = control(pilot)
    rows = pilot.python(other_flag(pilot.data()))
    ok, comparison, lines = pilot.judge(rows)
    analyses = Counter(key[4:].split("/")[0] for key in comparison.open)
    print(f"safety set read from EFFFL: check passes: {ok}; {comparison.reproduced} of "
          f"{comparison.total} reproduced; differences in {len(analyses)} analyses")
    if ok or comparison.reproduced > 3000:
        problems.append("another population flag passes the check, or changes little")
    using = {a["id"] for a in pilot.reference.analyses.values()
             if a.get("analysisSetId") == SAFETY}
    if not set(analyses) <= using or len(analyses) < 20:
        problems.append(f"the differences are not in the analyses of the set: {sorted(analyses)}")
    # What these data cannot show: the intent-to-treat set in place of the safety set.
    data = pilot.data()
    for analysis in data["analyses"]:
        if analysis.get("analysisSetId") == SAFETY:
            analysis["analysisSetId"] = ITT
    same = changed(pilot, pilot.python(data))
    print(f"intent-to-treat set in place of the safety set: {len(same)} results change (both "
          "sets hold the same subjects in the pilot: not separable on these data)")
    if same:
        problems.append("the two sets differ on the pilot after all: use this case for D2")
    return problems


def d3_quantile(pilot: Pilot, tmp_path) -> list[str]:
    problems = control(pilot)
    rows = pilot.python(binding=r_definition(pilot))
    ok, comparison, lines = pilot.judge(rows)
    unlisted = sorted(key for key in comparison.open
                      if key not in {entry["result"] for entry in pilot.entries})
    operations = Counter(key.split("/")[1].rsplit("_", 1)[-1] for key in unlisted)
    fewer = 3711 - comparison.reproduced
    print(f"quantile definition r7: check passes: {ok}; {comparison.reproduced} of "
          f"{comparison.total} reproduced as printed, {fewer} fewer (E4: 49); at the precision "
          f"of the result pattern {len(unlisted)} new differences: {dict(operations)}")
    if ok:
        problems.append("another quantile definition passes the check")
    if fewer != 49:
        problems.append(f"{fewer} results fewer are reproduced as printed, E4 says 49")
    if len(unlisted) != 97:
        problems.append(f"{len(unlisted)} new differences at the precision of the pattern, "
                        "expected 97")
    if set(operations) - {"Q1", "Q3"}:
        problems.append(f"differences outside the quartiles: {dict(operations)}")
    if any(rows[key]["method_id"] != "summary.continuous" for key in unlisted):
        problems.append("a difference is not a result of summary.continuous")
    # The options hash says which rows were computed otherwise.
    stamped = {key for key in rows
               if rows[key]["method_options_hash"] != pilot.gold[key]["method_options_hash"]}
    if not set(unlisted) <= stamped or any(
            rows[key]["method_id"] != "summary.continuous" for key in stamped):
        problems.append("the options hash does not mark the rows of the changed method")
    return problems


def d4_subset(pilot: Pilot, tmp_path) -> list[str]:
    problems = control(pilot)
    rows = pilot.python(without_subset(pilot.data(), OVERVIEW))
    ok, comparison, lines = pilot.judge(rows)
    unlisted = sorted(key for key in comparison.open
                      if key not in {entry["result"] for entry in pilot.entries})
    print(f"{OVERVIEW} without its data subset: check passes: {ok}; new differences "
          f"{len(unlisted)}")
    if ok or not unlisted:
        problems.append("a dropped data subset passes the check")
    if any(not key.startswith(f"ard:{OVERVIEW}/") for key in unlisted):
        problems.append("differences outside the analysis that lost its subset")
    # The same for every analysis that names a data subset. A defect the
    # reference cannot show is named as such; one it could show must be caught.
    with_subset = [a["id"] for a in pilot.reference.analyses.values() if a.get("dataSubsetId")]
    outcome: dict[str, list[str]] = {"caught": [], "changes no result": [],
                                     "changes only results the reference does not list": []}
    for analysis_id in with_subset:
        rows = pilot.python(without_subset(pilot.data(), analysis_id))
        passes, comparison, _ = pilot.judge(rows)
        moved = changed(pilot, rows)
        if not passes:
            outcome["caught"].append(analysis_id)
        elif not moved:
            outcome["changes no result"].append(analysis_id)
        elif not any(key in comparison.reference for key in moved):
            outcome["changes only results the reference does not list"].append(analysis_id)
        else:
            problems.append(f"{analysis_id} without its data subset changes results the "
                            "reference lists, and passes the check")
    print(f"each of the {len(with_subset)} analyses with a data subset, one at a time:")
    for name, found in outcome.items():
        print(f"  {name}: {len(found)}{' (' + ', '.join(found) + ')' if name != 'caught' else ''}")
    if len(outcome["caught"]) < 15:
        problems.append(f"only {len(outcome['caught'])} of {len(with_subset)} are caught")
    return problems


def d5_engines(pilot: Pilot, tmp_path) -> list[str]:
    """Rule R11: a defect in one engine's input alone must show as a disagreement."""
    lines, disagreements = results.agreement(pilot.gold, pilot.r(tmp_path / "control"))
    print(f"unchanged: {lines[0]}")
    problems = [f"the engines disagree on the unchanged inputs: {disagreements[:3]}"] \
        if disagreements else []
    planted = {
        "low and high dose exchanged": {"data": exchange_arms(pilot.data())},
        "safety set read from EFFFL": {"data": other_flag(pilot.data())},
        "quantile definition r7": {"binding": r_definition(pilot)},
        f"{OVERVIEW} without its data subset": {"data": without_subset(pilot.data(), OVERVIEW)},
    }
    for number, (name, change) in enumerate(planted.items(), start=1):
        rows = pilot.r(tmp_path / f"planted{number}", **change)
        lines, disagreements = results.agreement(pilot.gold, rows)
        print(f"R engine alone, {name}: {len(disagreements)} results disagree")
        if not disagreements:
            problems.append(f"{name}, in the R engine alone: the engines are said to agree")
    return problems


def d6_proofs(pilot: Pilot, tmp_path) -> list[str]:
    """Proofs that prove nothing, planted in the kit's own exceptions (review of real-2, F2).

    The reviewer's cases A3 and A8 to A11, each on the entry it was found
    on, and the proof the median of height had until real-3a. Every one
    passed the check of real-2. Each must fail now, for the reason given.
    """
    problems = control(pilot)
    option = {"method": "summary.continuous", "option": "quantile_definition"}
    race = "ard:An03_05_Race_Summ_ByTrt/Mth01_CatVar_Summ_ByGrp_1_n/AnlsGrouping_01_Trt_1/"
    zero_of_race = sorted(key for key, row in pilot.gold.items()
                          if key.startswith(race) and row["raw_value"] == 0)
    if not zero_of_race:
        return [*problems, "no count of 0 among the race counts of the placebo arm: A11 "
                           "cannot be planted"]
    placebo = ETHNIC_N_LOW.replace(LOW, "AnlsGrouping_01_Trt_1")
    planted = {
        "A3 an exchanged count, proven by the placebo arm, which has the same value": (
            ETHNIC_N_LOW, {"kind": "value_of_other_result", "result": placebo},
            "the two are not exchanged"),
        "A8 the quartile of age, by an option with one value": (
            AGE_Q1_HIGH, {"kind": "no_alternative", "method": "summary.continuous",
                          "option": "sd_denominator"},
            "no value of sd_denominator changes a result of the operation"),
        "A9 an exchanged mean, as the same under every quantile definition": (
            HEIGHT_MEAN_HIGH, {"kind": "same_under_every", **option},
            "no value of quantile_definition changes a result of the operation"),
        "A10 the same mean, as given by no quantile definition": (
            HEIGHT_MEAN_HIGH, {"kind": "no_alternative", **option},
            "no value of quantile_definition changes a result of the operation"),
        "A11 no records, by a count of 0 of another analysis": (
            NO_P_VALUE, {"kind": "no_records", "zero": zero_of_race[:1]},
            "is not a count of the cell's own groups"),
        "no records, by the count of one of the two compared arms": (
            NO_P_VALUE, {"kind": "no_records", "zero": [
                "ard:An07_10_SocPt_Summ_ByTrt/Mth01_CatVar_Summ_ByGrp_1_n/AnlsGrouping_01_Trt_1/"
                "=VASCULAR%20DISORDERS/=WOUND%20HAEMORRHAGE"]},
            "one count per compared group is needed"),
        "the median of height, as the same under every quantile definition": (
            HEIGHT_MEDIAN_LOW, {"kind": "same_under_every", **option},
            "no value of quantile_definition changes a result of the operation"),
    }
    by_result = {entry["result"]: entry for entry in pilot.entries}
    if pilot.gold[placebo]["raw_value"] != 3 or by_result[ETHNIC_N_LOW]["embedded"] != "3":
        problems.append("A3 needs a placebo count equal to the embedded count of the low dose arm")
    for name, (key, proof, message) in planted.items():
        entries = [dict(entry, proof=proof) if entry["result"] == key else entry
                   for entry in pilot.entries]
        ok, _, lines = pilot.judge(pilot.gold, entries)
        unexplained = [line for line in lines if line.startswith("  unexplained:")]
        print(f"{name}: check passes: {ok}"
              + (f"; {unexplained[0].split(': ', 2)[-1]}" if unexplained else ""))
        if ok or len(unexplained) != 1 or key not in unexplained[0]:
            problems.append(f"{name}: the proof passes, or more than this entry fails")
        elif message not in unexplained[0]:
            problems.append(f"{name}: fails for another reason: {unexplained[0]}")
    return problems + wrong_population(pilot)


# D6, the review of real-3a (F5): a defect of ours, not of the reference.
WRONG_POPULATION = "An08_01_Obs_Summ_ByTrt"


def wrong_population(pilot: Pilot) -> list[str]:
    """One analysis of ours reads its population from EFFFL; the reference is unchanged.
    No quartile or median that differs then may be proven an error of the reference: the n,
    the minimum and the maximum of its cell are not reproduced. Without that question the two
    proofs accept some (the review counted 36), which shows the plant reaches the check."""
    from unittest import mock

    data = pilot.data()
    chosen = next(s for s in data["analysisSets"] if s["id"] == SAFETY)
    planted = dict(copy.deepcopy(chosen), id="AnalysisSet_Planted_EFF")
    planted["condition"]["variable"] = "EFFFL"
    data["analysisSets"].append(planted)
    next(a for a in data["analyses"] if a["id"] == WRONG_POPULATION)["analysisSetId"] = \
        planted["id"]
    event = ars.index(data)
    rows = pilot.python(data)
    tables = ard.load_tables(pilot.folder / build.ADAM, ars.columns(event, pilot.spec.subject_key))
    made: dict[tuple, results.Rows] = {}

    def build_with(method_id: str, option: str, value: object) -> results.Rows:
        if (method_id, option, value) not in made:
            binding = copy.deepcopy(pilot.spec.binding)
            binding.setdefault("options", {}).setdefault(method_id, {})[option] = value
            made[(method_id, option, value)] = results.by_id(ard.run(
                event, pilot.registry, ars.bind(event, pilot.registry, binding), tables,
                pilot.spec.subject_key))
        return made[(method_id, option, value)]

    engine = ard.Engine(event, pilot.registry, ars.bind(event, pilot.registry, pilot.spec.binding),
                        tables, pilot.spec.subject_key)
    evidence = results.Evidence(build_with, engine.cell_values, engine.compared_groups)
    comparison = results.compare_reference(pilot.reference, rows)
    quantiles = sorted(key for key in comparison.open if key.startswith(f"ard:{WRONG_POPULATION}/")
                       and key.split("/")[1].rsplit("_", 1)[-1] in ("Median", "Q1", "Q3"))
    proofs = ({"kind": "between_equal_values"},
              {"kind": "same_under_every", "method": "summary.continuous",
               "option": "quantile_definition"})
    accepted, before = Counter(), Counter()
    for key in quantiles:
        for proof in proofs:
            entry = {"result": key, "embedded": comparison.open[key][0],
                     "class": "reference_error", "proof": proof}
            explained, _ = results.judge_entries(comparison, [entry], rows, pilot.registry,
                                                 evidence)
            accepted[proof["kind"]] += key in explained
            with mock.patch.object(results, "_anchor_problem", lambda *args: None):
                explained, _ = results.judge_entries(comparison, [entry], rows, pilot.registry,
                                                     evidence)
            before[proof["kind"]] += key in explained
    print(f"{WRONG_POPULATION} with its population read from EFFFL: {len(comparison.open)} "
          f"differences, {len(quantiles)} of them quartiles and medians of the analysis; "
          f"proven errors of the reference: {dict(accepted)}; without the question of the n, "
          f"the minimum and the maximum: {dict(before)}")
    problems = []
    if sum(accepted.values()):
        problems.append(f"a wrong population of ours is proven an error of the reference: "
                        f"{dict(accepted)}")
    if not sum(before.values()):
        problems.append("no proof accepts these differences even without the question of the "
                        "n, the minimum and the maximum: the plant does not reach the check")
    return problems


# ---- real-3a: the grid and the trace of its cells (ADR-005) ---------------------------


# The output D7 and D8 plant in: the adverse event summary of real-3a. Issue #31 builds the
# demographics before it and the table by organ class and term after it.
SUMMARY_OUTPUT = "Out14-3-1-1"


def _display(pilot: Pilot):
    """The adverse event summary: its layout, its built grid, the classes of its results."""
    shown = next(display for display in pilot.spec.displays if display.output == SUMMARY_OUTPUT)
    spec = layouts.read(pilot.folder / shown.layout)
    with open(pilot.folder / build.GRID / f"{shown.output}.json", encoding="ascii") as handle:
        made = json.load(handle)
    comparison = results.compare_reference(pilot.reference, pilot.gold)
    if pilot.evidence is None:
        pilot.evidence = build.proof_evidence(pilot.root, pilot.folder, pilot.spec)
    explained, _ = results.judge_entries(comparison, pilot.entries, pilot.gold, pilot.registry,
                                         pilot.evidence)
    return shown, spec, made, {key: entry["class"] for key, entry in explained.items()}


def d7_display(pilot: Pilot, tmp_path) -> list[str]:
    """P2 for grid text: what the comparison with the formatted values must see.

    Planted in the layout (another pattern, a row or the header left out,
    rows in another order), in the results (the arms exchanged in one
    analysis, a percent of another denominator) and in the grid file (a
    text, an ARD row). Each must fail. The example's ARS file formats
    results, not cells; its table shell, which the kit pins, shows the cells:
    the order of the parts of a cell, the text between them, the mask of the
    count and the header are held against it (the review of real-3a, F1),
    and a part that shows the percent of another row is refused by the
    layout (F3). No result of this output lies on a half, so the rounding
    rule cannot be told apart: that is printed, not counted as caught.
    """
    from specfirst.machine import shells

    shown, spec, made, classes = _display(pilot)
    event, rows = pilot.reference, pilot.gold
    found = grid.compare_reference(event, spec, made, rows, classes)
    print(found.lines()[0])
    problems = [f"the unchanged grid does not pass: {p}" for p in found.problems[:3]]
    # The build's stamp of unconfirmed decisions is left out (ADR-030, decision 1).
    again = grid.build(event, spec, rows)
    if {**made, "footnotes": unconfirmed.without_stamp(made.get("footnotes"))} != {
            **again, "footnotes": unconfirmed.without_stamp(again.get("footnotes"))}:
        problems.append("the grid of the build is not what the layout and the ARD give")
    if (found.cells, found.results, found.equal) != (27, 51, 27) or found.no_reference:
        problems.append(f"expected 27 cells that show 51 results, all equal: {found.lines()[0]}")
    if shown.shell is None:
        return [*problems, f"kit.yaml names no table shell for {shown.output}"]
    table_shell = shells.read(pilot.folder / shown.shell)
    held = shells.compare(grid.shell(event, spec), table_shell)
    print(f"the mock shell against {Path(shown.shell).name}: {held.rows} rows held, "
          f"{held.lines} rows of the shell with cells, {len(held.problems)} problems")
    problems += [f"the unchanged mock shell does not pass: {p}" for p in held.problems[:3]]
    with open(pilot.folder / shown.layout, encoding="ascii") as handle:
        given = yaml.safe_load(handle)

    def with_layout(change) -> grid.DisplayComparison:
        """The planted layout: the comparison with the formatted values, and its mock shell
        against the table shell. A layout that the builder refuses is a problem too."""
        data = copy.deepcopy(given)
        change(data)
        other = layouts.parse(data)
        try:
            found = grid.compare_reference(event, other, grid.build(event, other, rows), rows,
                                           classes)
            found.problems += shells.compare(grid.shell(event, other), table_shell).problems
        except grid.GridError as error:
            found = grid.DisplayComparison(other.output, problems=[f"refused: {error}"])
        return found

    def exchanged_rows(data: dict) -> None:
        listed = data["rows"][1]["analyses"]
        listed[0], listed[1] = listed[1], listed[0]

    body = given["rows"][1]["parts"]
    in_layout = {
        "the percent under the pattern (XX.X), without the blank":
            lambda d: d["rows"][1]["parts"]["pct"].update(pattern="(XX.X)"),
        "the percent with two decimals":
            lambda d: d["rows"][1]["parts"]["pct"].update(pattern="( XX.XX)"),
        "the count with one decimal":
            lambda d: d["rows"][1]["parts"]["n"].update(pattern="XX.X"),
        "the header count without its brackets":
            lambda d: d["rows"][0]["parts"]["N"].update(pattern="N=XX"),
        "the percent in place of the count":
            lambda d: d["rows"][1]["parts"]["n"].update(operation=body["pct"]["operation"],
                                                        pattern="XXX"),
        "the last row left out": lambda d: d["rows"][1]["analyses"].pop(),
        "the header left out": lambda d: d["rows"].pop(0),
        "the first two rows in the other order": exchanged_rows,
        # What the formatted values cannot show, and the table shell does (F1).
        "the percent before the count": lambda d: d["rows"][1].update(cell="{pct} {n}"),
        "another text between the count and the percent":
            lambda d: d["rows"][1].update(cell="{n}/{pct}"),
        "the header as N={N}": lambda d: d["rows"][0].update(cell="N={N}"),
        "the count under the mask XXX (the same texts, another shell)":
            lambda d: d["rows"][1]["parts"]["n"].update(pattern="XXX"),
        "another label of a row": lambda d: d["rows"][1]["analyses"].__setitem__(
            0, {"id": d["rows"][1]["analyses"][0], "label": "Any TEAE"}),
        "the rows without the line above them": lambda d: d["rows"][1].pop("section"),
        # A part that shows the percent of another row (F3): refused by the layout.
        "the percent of the second row in the first": lambda d: d["rows"][1]["parts"][
            "pct"].update(analysis=d["rows"][1]["analyses"][1]),
    }
    for name, change in in_layout.items():
        other = with_layout(change)
        print(f"layout, {name}: {len(other.differing)} cells differ, {len(other.problems)} "
              "problems")
        if not other.problems:
            problems.append(f"layout, {name}: passes")

    def with_rows(changed: results.Rows) -> grid.DisplayComparison:
        comparison = results.compare_reference(event, changed)
        explained, _ = results.judge_entries(comparison, pilot.entries, changed, pilot.registry,
                                             pilot.evidence)
        return grid.compare_reference(
            event, spec, grid.build(event, spec, changed), changed,
            {key: entry["class"] for key, entry in explained.items()})

    of_others = {key: dict(row) for key, row in rows.items()}
    for key, row in rows.items():  # the percent of every arm with the placebo arm below it
        if row["analysis_id"] == OVERVIEW and row["operation_id"].endswith("_pct"):
            count = rows[key.replace("_2_pct", "_1_n")]["raw_value"]
            of_others[key]["raw_value"] = 100.0 * count / 86
    in_rows = {
        f"low and high dose exchanged in {OVERVIEW}": exchanged_in(rows, OVERVIEW),
        "every percent of the first row with the placebo arm as its denominator": of_others,
    }
    for name, changed_rows in in_rows.items():
        other = with_rows(changed_rows)
        print(f"results, {name}: {len(other.differing)} cells differ, {len(other.problems)} "
              "problems")
        if not other.problems or not other.differing:
            problems.append(f"results, {name}: passes")

    def with_grid(change) -> list[str]:
        """What the check of a build says of a grid file: its form, then its content."""
        value = copy.deepcopy(made)
        change(value)
        return grid.grid_problems(value, pilot.root) or grid.compare_reference(
            event, spec, value, rows, classes).problems

    def exchanged_texts(value: dict) -> None:
        cells = value["rows"][1]["cells"]
        cells[0]["text"], cells[2]["text"] = cells[2]["text"], cells[0]["text"]

    in_grid = {
        "a text changed": lambda g: g["rows"][1]["cells"][0].update(text="66 ( 76.7)"),
        "the texts of two cells of a row exchanged": exchanged_texts,
        "the cells of a row in another order": lambda g: g["rows"][1]["cells"].reverse(),
        "the ARD rows of a cell taken from the next row":
            lambda g: g["rows"][1]["cells"][0].update(ard=g["rows"][2]["cells"][0]["ard"]),
    }
    for name, change in in_grid.items():
        said = with_grid(change)
        print(f"grid file, {name}: {len(said)} problems"
              + (f", for example: {said[0][:110]}" if said else ""))
        if not said:
            problems.append(f"grid file, {name}: passes")
    # What these 51 results cannot show.
    planned = grid.plan(event, spec, rows)
    on_a_half = [item.ard for row in planned.rows for cell in row.cells for item in cell.shown
                 if _on_a_half(rows[item.ard]["raw_value"], item.pattern)]
    print(f"not separable on these data: the rounding rule; results of the output that lie on "
          f"a half at their displayed decimals: {len(on_a_half)} of {found.results}")
    if on_a_half:
        problems.append("a result lies on a half: plant another rounding rule for it")
    return problems


def _on_a_half(value: float | int | None, pattern: str) -> bool:
    """Whether a value is exactly halfway between two texts of its pattern."""
    from decimal import Decimal

    if value is None:
        return False
    decimals = len(methods.pattern_mask(pattern)[1].partition(".")[2])
    scaled = Decimal(repr(value)) * (Decimal(10) ** decimals)
    return scaled % 1 == Decimal("0.5")


def _graph_of(pilot: Pilot) -> tuple[list[dict], list[dict]]:
    folder = pilot.folder / build.GRAPH
    with open(folder / "nodes.jsonl", encoding="ascii") as nodes, \
            open(folder / "edges.jsonl", encoding="ascii") as edges:
        return [json.loads(line) for line in nodes], [json.loads(line) for line in edges]


def shows_problems(pilot: Pilot, edges: list[dict]) -> list[str]:
    """The `shows` edges against the grid builder (lesson 16).

    A result that a cell shows is changed: exactly the cells of this grid with
    a `shows` edge to it must get another text. Then every result that no cell
    of it shows is changed at once: the grid must stay as it is. A result may
    stand in other grids too (the count of a header, issue #31); their cells
    are not this grid's.
    """
    shown, spec, made, _ = _display(pilot)
    event, rows = pilot.reference, pilot.gold
    cells_of: dict[str, set[str]] = {}
    for edge in edges:
        if edge["type"] == "shows" and edge["from"].startswith(f"cell:{shown.output}/"):
            cells_of.setdefault(edge["to"], set()).add(edge["from"])
    texts = {cell["id"]: cell["text"] for row in made["rows"] for cell in row["cells"]}
    problems = []
    planned = grid.plan(event, spec, rows)
    used = sorted({item.ard for row in planned.rows for cell in row.cells for item in cell.shown})
    for key in used:
        changed = dict(rows)
        changed[key] = dict(rows[key], raw_value=rows[key]["raw_value"] + 1)
        other = grid.build(event, spec, changed)
        moved = {cell["id"] for row in other["rows"] for cell in row["cells"]
                 if cell["text"] != texts[cell["id"]]}
        if moved != cells_of.get(key, set()):
            problems.append(f"{key}: changing it changes the cells {sorted(moved)}; its shows "
                            f"edges come from {sorted(cells_of.get(key, set()))}")
    others = {key: (row if key in cells_of else dict(
        row, raw_value=None if row["raw_value"] is None else row["raw_value"] + 1))
        for key, row in rows.items()}
    again = grid.build(event, spec, others)
    if {**again, "footnotes": unconfirmed.without_stamp(again.get("footnotes"))} != {
            **made, "footnotes": unconfirmed.without_stamp(made.get("footnotes"))}:
        problems.append("with every result that no cell shows changed, the grid is another one")
    print(f"shows: {len(used)} results changed one at a time, {len(rows) - len(cells_of)} "
          f"results without a shows edge changed at once; {len(problems)} problems")
    return problems


def reads_problems(pilot: Pilot, edges: list[dict]) -> list[str]:
    """The `reads` edges against the engine (lesson 16).

    For every analysis behind the grid, the engine runs it, and the analyses
    its results are computed from, on changed data. First every column the
    engine is handed and these analyses have no `reads` edge to is emptied,
    then rolled by one row: the results of the analysis must stay the same.
    Then every column they do read is emptied: a result must change, or the
    change would prove nothing. (A roll alone would not do for that: a count
    by arm is the same when the arms are rolled over the subjects.)

    The results computed from the analysis alone (its counts) are held
    against its own `reads` edges alone: every column it has no edge to is
    emptied and rolled, even one the analysis of its denominator reads. So a
    single edge of the analysis that the other analysis covers is tested too
    (the review of real-3a, F4).
    """
    import numpy as np

    event = pilot.reference
    tables = ard.load_tables(pilot.folder / build.ADAM,
                             ars.columns(event, pilot.spec.subject_key))
    reads: dict[str, set[str]] = {}
    from_results: dict[str, set[str]] = {}
    computes_of: dict[str, set[str]] = {}
    for edge in edges:
        if edge["type"] == "reads":
            reads.setdefault(edge["from"], set()).add(edge["to"])
        elif edge["type"] == "computes" and edge["from"] in pilot.gold:
            # The ARD rows of the example; those of the kit's other result sets (the
            # efficacy tables of real-5a) are held against the R engine by D10.
            own = graph.ars_id(pilot.gold[edge["from"]]["analysis_id"])
            from_results.setdefault(own, set()).add(edge["to"])
            computes_of.setdefault(edge["from"], set()).add(edge["to"])

    def empty(values):
        if values.dtype == object:
            made = np.empty(len(values), dtype=object)
            made[:] = ""
            return made
        return np.full(len(values), np.nan)

    problems = []
    changed_columns = separate = 0
    for analysis in sorted(from_results):
        needed = from_results[analysis] | {analysis}
        columns = set().union(*(reads.get(name, set()) for name in needed))
        data = pilot.data()
        data["analyses"] = [a for a in data["analyses"] if graph.ars_id(a["id"]) in needed]
        only = ars.index(data)
        bound = ars.bind(only, pilot.registry, pilot.spec.binding)
        gold = {key: row for key, row in pilot.gold.items()
                if graph.ars_id(row["analysis_id"]) == analysis}

        def moved(change, read: bool, only=only, bound=bound, columns=columns,
                  gold=gold) -> tuple[list[str], int]:
            """The results of the analysis that change, and how many columns were changed."""
            other, count = {}, 0
            for name, table in tables.items():
                values = dict(table.columns)
                for column in table.columns:
                    if (graph.adam_id(name, column) in columns) == read:
                        values[column] = change(table.columns[column])
                        count += 1
                other[name] = ard.Table(name, table.rows, values, table.kinds)
            try:
                found = results.by_id(ard.run(only, pilot.registry, bound, other,
                                              pilot.spec.subject_key))
            except ard.EngineError:
                return sorted(gold), count
            return [key for key, row in gold.items() if key not in found or not results.same(
                found[key]["raw_value"], row["raw_value"])], count

        for name, change in (("emptied", empty), ("rolled", lambda v: np.roll(v, 1))):
            differing, count = moved(change, read=False)
            changed_columns += count
            if differing:
                problems.append(f"{analysis}: with the {count} columns it has no reads edge to "
                                f"{name}, {len(differing)} of its {len(gold)} results change, "
                                f"for example {differing[0]}")
        differing, count = moved(empty, read=True)
        if not differing:
            problems.append(f"{analysis}: emptying the {count} columns it reads changes none of "
                            "its results: the change proves nothing")
        alone = {key: row for key, row in gold.items() if computes_of.get(key) == {analysis}}
        if not alone or from_results[analysis] == {analysis}:
            continue  # nothing of it is computed with another analysis: tested above
        separate += 1
        for name, change in (("emptied", empty), ("rolled", lambda v: np.roll(v, 1))):
            differing, count = moved(change, read=False, columns=reads.get(analysis, set()),
                                     gold=alone)
            if differing:
                problems.append(f"{analysis}: with the {count} columns it has no reads edge to "
                                f"{name}, {len(differing)} of its {len(alone)} results computed "
                                f"from it alone change, for example {differing[0]}")
    print(f"reads: {len(from_results)} analyses; for each, the columns without a reads edge "
          f"emptied and rolled ({changed_columns} changes of a column in all), then the columns "
          f"it reads emptied; for {separate} of them the results computed from it alone, "
          f"against its own reads edges alone; {len(problems)} problems")
    return problems


def d8_trace(pilot: Pilot, tmp_path) -> list[str]:
    """P3 for the cells of the grid: complete paths, held against the builder and the engine."""
    shown, _, made, _ = _display(pilot)
    nodes, edges = _graph_of(pilot)
    # coverage.json holds every grid of the build (the efficacy tables of real-5a too).
    grids = {display.output: json.loads((pilot.folder / build.GRID / f"{display.output}.json")
                                        .read_text(encoding="utf-8"))
             for spec in kits.load_kit(pilot.root, KIT).results for display in spec.displays}
    assert grids[shown.output] == made
    # The edges of the example's grids are also held against the ARS file (F4 of the
    # review of real-3a).
    events = {display.output: (pilot.reference, pilot.spec.subject_key)
              for display in pilot.spec.displays}
    lines, problems = graph.check_cells(pilot.folder / build.GRAPH, grids, events)
    for line in lines:
        print(line)
    problems = [f"the unchanged graph does not pass: {p}" for p in problems[:3]]
    problems += shows_problems(pilot, edges)
    problems += reads_problems(pilot, edges)
    # Planted: an edge the builder or the ARS reading would have missed. The files
    # still agree with each other; only the engine and the builder can tell.
    subset = ("ars:" + OVERVIEW, "adam:ADAE.TRTEMFL")
    without_read = [e for e in edges if (e["from"], e["to"]) != subset]
    # One edge that the analysis of the denominator covers (F4): the analysis set.
    population = ("ars:" + OVERVIEW, "adam:ADSL.SAFFL")
    without_set = [e for e in edges if (e["from"], e["to"]) != population]
    cell = f"cell:{shown.output}/r2/c1"
    without_show = [e for e in edges if not (e["type"] == "shows" and e["from"] == cell)]
    planted = {
        f"the reads edge from {OVERVIEW} to ADAE.TRTEMFL left out":
            (lambda: reads_problems(pilot, without_read), len(edges) - len(without_read)),
        f"the reads edge from {OVERVIEW} to ADSL.SAFFL left out":
            (lambda: reads_problems(pilot, without_set), len(edges) - len(without_set)),
        f"the shows edges of {cell} left out":
            (lambda: shows_problems(pilot, without_show), len(edges) - len(without_show)),
    }
    for name, (check, removed) in planted.items():
        found = check()
        print(f"planted, {name} ({removed} edges): {len(found)} problems"
              + (f", for example: {found[0][:150]}" if found else ""))
        if not found or not removed:
            problems.append(f"{name}: not seen")
    # Planted in the files: gaps the static check itself must see, on the real graph. The
    # last three are single edges and a record that another one covers (F4).
    copied = tmp_path / "graph"
    percent = next(key for key in made["rows"][1]["cells"][0]["ard"] if key.split("/")[1]
                   .endswith("_pct"))
    with open(pilot.folder / build.GRAPH / "coverage.json", encoding="ascii") as handle:
        coverage = json.load(handle)
    one_read = copy.deepcopy(coverage)
    entry = one_read["analyses"]["ars:" + OVERVIEW]
    entry["reads"] = entry["reads"][:1]
    for name, keep, cover in (
        ("a result node left out",
         lambda r: r.get("id") != made["rows"][1]["cells"][0]["ard"][0], coverage),
        ("every computes edge left out", lambda r: r.get("type") != "computes", coverage),
        ("every reads edge left out", lambda r: r.get("type") != "reads", coverage),
        (f"the reads edge from {OVERVIEW} to ADSL.SAFFL left out",
         lambda r: (r.get("from"), r.get("to")) != population, coverage),
        ("the computes edge of one percent to the analysis of its denominator left out",
         lambda r: not (r.get("type") == "computes" and r.get("from") == percent
                        and r.get("to") != "ars:" + OVERVIEW), coverage),
        (f"coverage.json: {OVERVIEW} reads one column only", lambda r: True, one_read),
    ):
        shutil.copytree(pilot.folder / build.GRAPH, copied, dirs_exist_ok=True)
        removed = 0
        for file in ("nodes.jsonl", "edges.jsonl"):
            given = nodes if file == "nodes.jsonl" else edges
            records = [r for r in given if keep(r)]
            removed += len(given) - len(records)
            (copied / file).write_text("".join(json.dumps(r) + "\n" for r in records), "ascii")
        (copied / "coverage.json").write_text(json.dumps(cover), "ascii")
        _, found = graph.check_cells(copied, grids, events)
        found = [problem for problem in found if shown.output in problem]
        print(f"planted in the files, {name} ({removed} records): {len(found)} problems of "
              f"{shown.output}" + (f", for example: {found[0][:150]}" if found else ""))
        if not found or (cover is coverage and not removed):
            problems.append(f"{name}: the check of the files passes")
    return problems


# ---- real-5a: the efficacy tables against the CSR (ADR-012, ADR-015) --------------------

EFFICACY = "efficacy-adas"
W24 = "An_ADAS_W24"
MODEL_SUFFIXES = ("Dose", "PwPbo", "PwLow")
_EFFICACY: dict[int, Efficacy] = {}


@dataclass
class Efficacy:
    spec: kits.ResultSet
    event: ars.Event
    layouts: dict[str, layouts.Layout]  # output -> layout
    tables: dict[str, dict]  # output -> its CSR table, parsed from the page of the build's CSR
    entries: dict[str, list[dict]]  # output -> the kit's exceptions for its cells
    decisions: dict[str, dict]  # the kit's decision records by ID
    gold: results.Rows  # the gold ARD of the build
    texts: dict[str, list[dict]] | None = None  # output -> the exceptions for its texts
    # The kit's arm map, which the gate's comparison reads (build.arm_map; catalog-4d1,
    # review F8): the planned arms of its stated design by code and name.
    arms: tuple = ()


def efficacy(pilot: Pilot) -> Efficacy:
    if id(pilot) not in _EFFICACY:
        from specfirst.machine import csr

        kit = kits.load_kit(pilot.root, KIT)
        spec = next(s for s in kit.results if s.id == EFFICACY)
        inputs = build.result_inputs(pilot.root, pilot.folder, spec)
        found = {display.output: (layouts.read(pilot.folder / display.layout),
                                  csr.read_table(pilot.folder / display.reference.file,
                                                 display.reference.page,
                                                 display.reference.table))
                 for display in spec.displays}
        _EFFICACY[id(pilot)] = Efficacy(
            spec, inputs.event, {key: value[0] for key, value in found.items()},
            {key: value[1] for key, value in found.items()},
            kitexceptions.cells(pilot.folder, kit.exceptions),
            {record["id"]: record for name in kit.decisions
             for record in results_jsonl(pilot.folder / name)},
            results.by_id(results_jsonl(pilot.folder / build.ARD / f"{EFFICACY}.jsonl")),
            kitexceptions.texts(pilot.folder, kit.exceptions), build.arm_map(kit))
    return _EFFICACY[id(pilot)]


def results_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def efficacy_rows(pilot: Pilot, eff: Efficacy, data: dict, work: Path) -> results.Rows:
    """Both engines on a changed reporting event, merged as the build merges them."""
    event = ars.index(data)
    assert event.problems == []
    bound = ars.bind(event, pilot.registry, eff.spec.binding)
    tables = ard.load_tables(pilot.folder / build.ADAM, ars.columns(event, eff.spec.subject_key))
    python = ard.run(event, pilot.registry, bound, tables, eff.spec.subject_key)
    work.mkdir(parents=True, exist_ok=True)
    path = work / "event.json"
    path.write_text(json.dumps(data), encoding="ascii")
    other, meta, _ = rengine.run(pilot.root, work, path, registry.json_path(pilot.root), bound,
                                 tables, eff.spec.subject_key)
    assert rengine.data_problems(meta, tables) == []
    return results.by_id(build.gold_rows(python, other, pilot.registry))


def efficacy_problems(eff: Efficacy, rows: results.Rows, event: ars.Event | None = None,
                      tables: dict | None = None, entries: dict | None = None) -> list[str]:
    """The check of the gate on every output: each grid against its CSR table."""
    problems = []
    for output, layout in sorted(eff.layouts.items()):
        try:
            made = grid.build(event or eff.event, layout, rows)
        except grid.GridError as error:
            problems.append(f"{output}: the grid cannot be built: {error}")
            continue
        compared = build.csr_against(made, (tables or eff.tables)[output], event or eff.event,
                                     layout, rows, (entries or eff.entries).get(output, []),
                                     eff.decisions, (eff.texts or {}).get(output, []),
                                     arms=eff.arms)
        problems += [f"{output}: {problem}" for problem in compared.problems]
    return problems


_HELD: dict[int, dict] = {}


def _held(pilot: Pilot) -> dict:
    """What `build.decision_checks` reads of the built kit: the records of every decisions
    file, every reporting event with its engine over the built ADaM data, the standard the
    kit names, the columns the build writes and the documents of the quotes."""
    if id(pilot) not in _HELD:
        from specfirst.compile import house as houses
        from specfirst.machine import decisions

        kit = kits.load_kit(pilot.root, KIT)
        nodes = results_jsonl(pilot.folder / build.GRAPH / "nodes.jsonl")
        _HELD[id(pilot)] = {
            "records": [record for name in kit.decisions
                        for record in decisions.load(pilot.folder / name)],
            "events": {spec.id: _engine(pilot, spec, build.result_inputs(
                pilot.root, pilot.folder, spec).event) for spec in kit.results},
            "sets": {spec.id: spec for spec in kit.results},
            "standard": houses.load_pair(pilot.root, *kit.standard) if kit.standard else None,
            "columns": {node["id"] for node in nodes if node["id"].startswith("adam:")},
            "quotes": decisions.kit_quotes(pilot.root, kit, pilot.folder)}
    return _HELD[id(pilot)]


def _engine(pilot: Pilot, spec: kits.ResultSet, event: ars.Event) -> tuple:
    bound = ars.bind(event, pilot.registry, spec.binding)
    tables = ard.load_tables(pilot.folder / build.ADAM, ars.columns(event, spec.subject_key))
    return (event, bound), ard.Engine(event, pilot.registry, bound, tables, spec.subject_key)


def decision_problems(pilot: Pilot, change=None, events: dict[str, dict] | None = None
                      ) -> list[str]:
    """The gate's check `decisions` on the built kit, whole as the build runs it: the last
    visit of the mixed model is held on the data (review of real-5b, G2), and a record binds
    elements of more events than one (real-5), so a part of the files or of the events gives
    problems that no plant made. `change` gives a planted record for a record, `events` the
    planted data of a result set by its ID."""
    from specfirst.machine import decisions

    held = _held(pilot)
    records = [change(record) if change else record for record in held["records"]]
    given = {**held["events"], **{name: _engine(pilot, held["sets"][name], ars.index(data))
                                  for name, data in (events or {}).items()}}
    return decisions.problems(pilot.root, records, [pair for pair, _ in given.values()],
                              pilot.registry, [engine for _, engine in given.values()],
                              held["standard"], held["columns"], held["quotes"])[1]


def record_plants(pilot: Pilot, planted: dict[str, tuple]) -> list[str]:
    """The records against the events: none unchanged, and each plant (the record that must
    be named, then the arguments of `decision_problems`) seen by problems of that record
    alone. A count above none would not do: problems that stand without the plant would
    hide a plant that no longer works."""
    found = decision_problems(pilot)
    print(f"decision records, unchanged: {len(found)} problems"
          + (f", for example: {found[0][:160]}" if found else ""))
    problems = [f"decision records, unchanged: {len(found)} problems"] if found else []
    for name, (record, change, events) in planted.items():
        found = decision_problems(pilot, change, events)
        others = [problem for problem in found if not problem.startswith(f"{record}: ")]
        print(f"decision records, {name}: {len(found)} problems, {len(others)} of them not of "
              f"{record}" + (f", for example: {found[0][:160]}" if found else ""))
        if not found or others:
            problems.append(f"decision records, {name}: {len(found)} problems, {len(others)} "
                            f"of them not of {record}")
    return problems


def _parameters(data: dict, suffixes: tuple[str, ...], change,
                prefix: str = "An_ADAS_W") -> dict:
    """The event with the programmingCode parameters of some analyses changed: by default
    those of the ANCOVA of every week (real-5a), whose IDs start with An_ADAS_W."""
    for analysis in data["analyses"]:
        if analysis["id"].startswith(prefix) and analysis["id"].rsplit("_", 1)[-1] in suffixes:
            code = analysis["programmingCode"]
            code["parameters"] = change([dict(p) for p in code["parameters"]])
    return data


def d9_efficacy(pilot: Pilot, tmp_path) -> list[str]:
    """Defects planted in the efficacy tables: each must fail the check of the gate.

    In the reporting event, run by both engines: a decision the CSR's numbers
    rest on taken another way. In the reference and in the kit's exceptions:
    a changed cell of the CSR, and exceptions that are stale, missing or prove
    nothing. One defect the CSR cannot show is printed, not counted: the
    weights of the LS means change no printed cell (the tables print
    differences of LS means only).
    """
    eff = efficacy(pilot)
    problems = []
    control_problems = efficacy_problems(eff, eff.gold)
    print(f"unchanged: {len(control_problems)} problems")
    if control_problems:
        return ["the unchanged inputs do not pass the check", *control_problems[:5]]

    def data() -> dict:
        return copy.deepcopy(eff.event.data)

    def no_baseline(parameters):
        return [p for p in parameters if p["name"] != "covariates"]

    def by_rank(parameters):
        return [dict(p, value=["group_rank"]) if p["name"] == "dose" else p for p in parameters]

    def site_ids(parameters):
        return [dict(p, value=["SITEID"]) if p["name"] == "factors" else p for p in parameters]

    def asymptotic(parameters):
        return [*parameters, {"name": "df", "value": ["asymptotic"]}]

    def other_reference(parameters):
        return [dict(p, value=["Grp_Low"]) if p["name"] == "reference" else p
                for p in parameters]

    def itt(value: dict) -> dict:
        chosen = value["analysisSets"][0]
        assert chosen["condition"]["variable"] == "EFFFL"
        chosen["condition"]["variable"] = "ITTFL"
        return value

    def week16(value: dict) -> dict:
        subset = next(s for s in value["dataSubsets"] if s["id"] == "DS_ADAS_W24")
        visit = subset["compoundExpression"]["whereClauses"][1]["condition"]
        assert visit["value"] == ["Week 24"]
        visit["value"] = ["Week 16"]
        return value

    in_event = {
        "the ANCOVA without the baseline covariate":
            _parameters(data(), MODEL_SUFFIXES, no_baseline),
        "the dose as the rank of the group": _parameters(data(), ("Dose",), by_rank),
        "the site in place of the pooled site group":
            _parameters(data(), MODEL_SUFFIXES, site_ids),
        "the comparisons with asymptotic degrees of freedom":
            _parameters(data(), ("PwPbo", "PwLow"), asymptotic),
        "the comparison with placebo made against the low dose":
            _parameters(data(), ("PwPbo",), other_reference),
        "the intent-to-treat set in place of the efficacy set": itt(data()),
        "week 16 in place of week 24": week16(data()),
    }
    for number, (name, value) in enumerate(in_event.items()):
        rows = efficacy_rows(pilot, eff, value, tmp_path / f"event-{number}")
        found = efficacy_problems(eff, rows, ars.index(value))
        print(f"planted, {name}: {len(found)} problems"
              + (f", for example: {found[0][:160]}" if found else ""))
        if not found:
            problems.append(f"{name}: not seen")
    # The decision records against the events: the ANCOVA without the baseline is not
    # what custom:eff-model-terms says (gate check `decisions`).
    name = "the ANCOVA without the baseline covariate"
    problems += record_plants(pilot, {
        name: ("custom:eff-model-terms", None, {EFFICACY: in_event[name]})})
    # The weights of the LS means: the LS means change, and no printed cell does.
    value = _parameters(data(), ("LSM",), lambda ps: [
        dict(p, value=["equal"]) if p["name"] == "weights" else p for p in ps])
    rows = efficacy_rows(pilot, eff, value, tmp_path / "weights")
    moved = [key for key, row in eff.gold.items() if "_LSM/" in key and not results.same(
        rows[key]["raw_value"], row["raw_value"])]
    found = efficacy_problems(eff, rows, ars.index(value))
    print(f"what the CSR cannot show: the LS means with equal weights change {len(moved)} "
          f"results of the LS means and {len(found)} cells (the tables print no LS mean)")
    if not moved or found:
        problems.append("the weights of the LS means: expected changed LS means and no "
                        f"changed cell, found {len(moved)} and {len(found)}")
    # In the reference and in the exceptions.
    changed_table = copy.deepcopy(eff.tables)
    line = next(line for line in changed_table["Out14-3-01"]["lines"]
                if line["label"].startswith("p-value(Dose"))
    assert line["cells"][2] == "0.245"
    line["cells"][2] = "0.254"
    as_printed = data()
    for method in as_printed["methods"]:
        for operation in method["operations"]:
            if operation["id"] in ("Mth_AncovaPw_3_lcl", "Mth_AncovaPw_4_ucl"):
                operation["resultPattern"] = "X.X"
    first = eff.entries["Out14-3-01"][0]
    planted = {
        "a cell of the CSR changed (0.245 to 0.254)":
            lambda: efficacy_problems(eff, eff.gold, tables=changed_table),
        "the confidence limits shown with the CSR's 1 decimal (the 9 exceptions are stale)":
            lambda: efficacy_problems(eff, eff.gold, event=ars.index(as_printed)),
        "an exception whose other pattern proves nothing (3 decimals)": lambda: efficacy_problems(
            eff, eff.gold, entries={**eff.entries, "Out14-3-01": [dict(first, proof={
                "kind": "other_pattern", "patterns": {"lower": "X.XXX", "upper": "X.XXX"}}),
                *eff.entries["Out14-3-01"][1:]]}),
        "an exception left out": lambda: efficacy_problems(
            eff, eff.gold, entries={**eff.entries, "Out14-3-01": eff.entries["Out14-3-01"][1:]}),
        "an exception with the class reference_error": lambda: efficacy_problems(
            eff, eff.gold, entries={**eff.entries, "Out14-3-01": [
                dict(first, **{"class": "reference_error"}), *eff.entries["Out14-3-01"][1:]]}),
        "an exception that names no decision record": lambda: efficacy_problems(
            eff, eff.gold, entries={**eff.entries, "Out14-3-01": [
                dict(first, decision="custom:none"), *eff.entries["Out14-3-01"][1:]]}),
    }
    for name, check in planted.items():
        found = check()
        print(f"planted, {name}: {len(found)} problems"
              + (f", for example: {found[0][:160]}" if found else ""))
        if not found:
            problems.append(f"{name}: not seen")
    return problems


def d10_trace_model(pilot: Pilot, tmp_path) -> list[str]:
    """The `reads` edges of the model-based analyses against the R engine (lesson 16).

    D8 for the analyses only the R engine runs. The analyses of the three
    tables that fit a model are run on the columns the event hands over, with
    every column they have no `reads` edge to emptied, then rolled by one
    row: their results must stay the same. With every column they read
    emptied, a result must change. Planted: the edge to ADQSADAS.BASE, the
    covariate of the model (a parameter of the analysis, not a variable, a
    set or a grouping), left out: its roll must be seen.
    """
    import numpy as np

    eff = efficacy(pilot)
    _, edges = _graph_of(pilot)
    names = {f"{W24.replace('W24', week)}_{suffix}" for week in ("W24", "W08", "W16")
             for suffix in MODEL_SUFFIXES}
    data = copy.deepcopy(eff.event.data)
    data["analyses"] = [a for a in data["analyses"] if a["id"] in names]
    only = ars.index(data)
    bound = ars.bind(only, pilot.registry, eff.spec.binding)
    tables = ard.load_tables(pilot.folder / build.ADAM,
                             ars.columns(eff.event, eff.spec.subject_key))
    gold = {key: row for key, row in eff.gold.items() if row["analysis_id"] in names}
    path = tmp_path / "event.json"
    path.write_text(json.dumps(data), encoding="ascii")

    def empty(values):
        if values.dtype == object:
            made = np.empty(len(values), dtype=object)
            made[:] = ""
            return made
        return np.full(len(values), np.nan)

    def moved(columns: set[str], change, read: bool, tag: str) -> tuple[list[str], int]:
        other, count = {}, 0
        for name, table in tables.items():
            values = dict(table.columns)
            for column in table.columns:
                if (graph.adam_id(name, column) in columns) == read:
                    values[column] = change(table.columns[column])
                    count += 1
            other[name] = ard.Table(name, table.rows, values, table.kinds)
        try:
            rows, _, _ = rengine.run(pilot.root, tmp_path / tag, path,
                                     registry.json_path(pilot.root), bound, other,
                                     eff.spec.subject_key)
        except rengine.REngineError:
            return sorted(gold), count
        found = results.by_id(rows)
        return [key for key, row in gold.items() if key not in found or not results.same(
            found[key]["raw_value"], row["raw_value"])], count

    def check(edges_used: list[dict], tag: str) -> list[str]:
        reads: set[str] = set()
        for name in names:
            reads |= {edge["to"] for edge in edges_used
                      if edge["type"] == "reads" and edge["from"] == graph.ars_id(name)}
        found = []
        for label, change in (("emptied", empty), ("rolled", lambda v: np.roll(v, 1))):
            differing, count = moved(reads, change, False, f"{tag}-{label}")
            print(f"  {tag}: the {count} columns without a reads edge {label}: "
                  f"{len(differing)} of {len(gold)} results change")
            if differing:
                found.append(f"with the {count} columns they have no reads edge to {label}, "
                             f"{len(differing)} results change, for example {differing[0]}")
        differing, count = moved(reads, empty, True, f"{tag}-read")
        if not differing:
            found.append(f"emptying the {count} columns they read changes no result")
        return found

    problems = check(edges, "unchanged")
    if not any(edge["type"] == "reads" and edge["to"] == "adam:ADQSADAS.BASE"
               and edge["from"] == graph.ars_id(f"{W24}_Dose") for edge in edges):
        problems.append("no reads edge from the dose-response analysis to ADQSADAS.BASE")
    without = [edge for edge in edges if not (
        edge["type"] == "reads" and edge["to"] == "adam:ADQSADAS.BASE")]
    found = check(without, "planted")
    print(f"planted, the reads edges to ADQSADAS.BASE left out ({len(edges) - len(without)} "
          f"edges): {len(found)} problems" + (f", for example: {found[0][:150]}" if found else ""))
    if not found:
        problems.append("the reads edges to ADQSADAS.BASE left out: not seen")
    return problems


# ---- real-5b: Tables 14-3.11 and 14-3.13 against the CSR (amendment of real-5b) --------

CIBIC = "efficacy-cibic"
MMRM = "An_ADAS_MMRM"
_EFFICACY_5B: dict[int, dict[str, Efficacy]] = {}


def efficacy_5b(pilot: Pilot) -> dict[str, Efficacy]:
    """The two result sets of real-5b, each with the outputs of real-5b only."""
    if id(pilot) not in _EFFICACY_5B:
        from specfirst.machine import csr

        kit = kits.load_kit(pilot.root, KIT)
        made = {}
        for set_id, outputs in ((EFFICACY, ("Out14-3-11",)), (CIBIC, ("Out14-3-13",))):
            spec = next(s for s in kit.results if s.id == set_id)
            inputs = build.result_inputs(pilot.root, pilot.folder, spec)
            displays = [d for d in spec.displays if d.output in outputs]
            made[set_id] = Efficacy(
                spec, inputs.event,
                {d.output: layouts.read(pilot.folder / d.layout) for d in displays},
                {d.output: csr.read_table(pilot.folder / d.reference.file, d.reference.page,
                                          d.reference.table) for d in displays},
                kitexceptions.cells(pilot.folder, kit.exceptions),
                {record["id"]: record for name in kit.decisions
             for record in results_jsonl(pilot.folder / name)},
                results.by_id(results_jsonl(pilot.folder / build.ARD / f"{set_id}.jsonl")),
                kitexceptions.texts(pilot.folder, kit.exceptions), build.arm_map(kit))
        _EFFICACY_5B[id(pilot)] = made
    return _EFFICACY_5B[id(pilot)]


def _with_subset(data: dict, subset_id: str, change) -> dict:
    subset = next(s for s in data["dataSubsets"] if s["id"] == subset_id)
    subset["compoundExpression"]["whereClauses"] = change(
        subset["compoundExpression"]["whereClauses"])
    return data


def _seen(name: str, found: list[str], problems: list[str]) -> None:
    print(f"planted, {name}: {len(found)} problems"
          + (f", for example: {found[0][:170]}" if found else ""))
    if not found:
        problems.append(f"{name}: not seen")


def d11_efficacy_5b(pilot: Pilot, tmp_path) -> list[str]:
    """Defects planted in Tables 14-3.11 and 14-3.13: each must fail the check of the gate.

    In the reporting events, run by both engines: a decision the CSR's numbers
    rest on taken another way, among them gold taking the LS means averaged
    over the weeks, as the CSR does, where the SAP says Week 24 (the 12
    exceptions are then stale). In the references and in the exceptions: a
    changed cell of the CSR, and proofs that prove nothing. Against the
    decision records: an event that the records do not describe.
    """
    sets = efficacy_5b(pilot)
    adas, cibic = sets[EFFICACY], sets[CIBIC]
    problems = []
    for name, eff in sets.items():
        found = efficacy_problems(eff, eff.gold)
        print(f"unchanged, {name}: {len(found)} problems")
        if found:
            return [f"the unchanged inputs of {name} do not pass the check", *found[:5]]

    def mmrm(change, suffixes=("LSM", "PwPbo", "PwLow"), averaged=True) -> dict:
        value = copy.deepcopy(adas.event.data)
        value = _parameters(value, suffixes, change, prefix=MMRM)
        if averaged:  # the averaged analyses, which the proofs read, change alike
            value = _parameters(value, ("Avg",), change, prefix=MMRM)
        return value

    def option(name, given):
        return lambda ps: [dict(p, value=given) if p["name"] == name else p for p in ps]

    def cmh(change) -> dict:
        return _parameters(copy.deepcopy(cibic.event.data), ("Cmh",), change, prefix="An_CIBIC")

    def locf_too(clauses):
        return [c for c in clauses if c["condition"]["variable"] != "DTYPE"]

    def observed_only(clauses):
        return [*clauses, {"level": 2, "order": len(clauses) + 1, "condition": {
            "dataset": "ADQSCIBC", "variable": "DTYPE", "comparator": "EQ", "value": [""]}}]

    def population_percent(value: dict) -> dict:
        for analysis in value["analyses"]:
            for item in analysis.get("referencedAnalysisOperations") or []:
                if item["referencedOperationRelationshipId"].endswith("_DEN"):
                    item["analysisId"] = "An_CIBIC_EFF_N"
        return value

    def week24_alone_on_locf(value: dict) -> dict:
        """Gold's analyses on the records LOCF adds; the averaged ones as they are."""
        subset = copy.deepcopy(next(s for s in value["dataSubsets"]
                                    if s["id"] == "DS_ADAS_MMRM"))
        subset["id"] = "DS_ADAS_MMRM_LOCF"
        subset["compoundExpression"]["whereClauses"] = locf_too(
            subset["compoundExpression"]["whereClauses"])
        value["dataSubsets"].append(subset)
        for analysis in value["analyses"]:
            if analysis["id"] in (f"{MMRM}_LSM", f"{MMRM}_PwPbo", f"{MMRM}_PwLow"):
                analysis["dataSubsetId"] = "DS_ADAS_MMRM_LOCF"
        return value

    in_adas = {
        # Gold's analyses alone, the averaged ones the proofs read as they are (review of
        # real-5b, F1): the proofs must not stand in for gold.
        "gold's analyses alone at 90% confidence": mmrm(
            lambda ps: [*ps, {"name": "confidence_level", "value": ["90"]}], averaged=False),
        "gold's analyses alone on the records LOCF adds":
            week24_alone_on_locf(copy.deepcopy(adas.event.data)),
        "the mixed model with the records LOCF adds":
            _with_subset(copy.deepcopy(adas.event.data), "DS_ADAS_MMRM", locf_too),
        "Satterthwaite in place of Kenward-Roger": mmrm(option("df", ["satterthwaite"])),
        "a Toeplitz covariance": mmrm(option("covariance", ["toeplitz"])),
        "no baseline by week": mmrm(option("by_visit", [])),
        "the site in place of the pooled site group": mmrm(option("factors", ["SITEID"])),
        "gold takes the LS means averaged over the weeks, as the CSR does":
            mmrm(option("at", ["average"]), averaged=False),
    }
    in_cibic = {
        "the CMH test of general association": cmh(option("statistic",
                                                          ["general_association"])),
        "the CMH test without strata": cmh(lambda ps: [p for p in ps if p["name"] != "strata"]),
        "the CMH test with rank scores": cmh(option("scores", ["rank"])),
        # At week 8 LOCF adds no record: nothing comes before it to carry forward.
        "week 24 with the observed records only, without LOCF": _with_subset(
            copy.deepcopy(cibic.event.data), "DS_CIBIC_W24", observed_only),
        "the percent of the efficacy population in place of the subjects of the week":
            population_percent(copy.deepcopy(cibic.event.data)),
    }
    number = 0
    for eff, planted in ((adas, in_adas), (cibic, in_cibic)):
        for name, value in planted.items():
            number += 1
            rows = efficacy_rows(pilot, eff, value, tmp_path / f"event-{number}")
            _seen(name, efficacy_problems(eff, rows, ars.index(value)), problems)
    # The decision records against the events (gate check `decisions`).
    def with_value(wanted: str, **value):
        return lambda record: (dict(record, value={**record["value"], **value})
                               if record["id"] == wanted else record)

    averaged = "gold takes the LS means averaged over the weeks, as the CSR does"
    general = "the CMH test of general association"
    problems += record_plants(pilot, {
        averaged: ("custom:eff-mmrm-visit", None, {EFFICACY: in_adas[averaged]}),
        general: ("custom:eff-cmh", None, {CIBIC: in_cibic[general]}),
        # Review of real-5b, G2 (the owner's answer of 2026-11-20): the visits by AVISIT,
        # text, in the record of the terms and in the six analyses alike, so that Week 8
        # is the last visit; every option is as its record says.
        "the visits by AVISIT, in custom:eff-mmrm-terms and the six analyses alike (G2)":
            ("custom:eff-mmrm-visit", with_value("custom:eff-mmrm-terms", visit=["AVISIT"]),
             {EFFICACY: mmrm(option("visit", ["AVISIT"]))}),
        "custom:eff-mmrm-visit names Week 16 as the last week (G2)":
            ("custom:eff-mmrm-visit", with_value("custom:eff-mmrm-visit", last="Week 16"), None),
    })
    # In the references and in the exceptions.
    tables = copy.deepcopy(cibic.tables)
    line = next(line for line in tables["Out14-3-13"]["lines"] if line["cells"] and
                line["cells"][3] == "0.2727")
    line["cells"][3] = "0.2737"
    entries_11 = adas.entries["Out14-3-11"]
    signed = next(n for n, e in enumerate(entries_11) if "display" in e["proof"])
    zero = next(n for n, e in enumerate(cibic.entries["Out14-3-13"]) if e["csr"] == "0")

    def replaced(eff, output, number, entry):
        listed = list(eff.entries[output])
        listed[number] = entry
        return {**eff.entries, output: listed}

    # Review of real-5b, G1: a pattern that carries the CSR's text around its mask.
    entries_13 = cibic.entries["Out14-3-13"]
    week8 = next(n for n, e in enumerate(entries_13) if e["cell"] == "cell:Out14-3-13/r2/c4")
    carried = {"p": "X.2727"}  # mask X: the p-value rounded to 0, then the CSR's ".2727"
    shown_13 = next(d for d in cibic.spec.displays if d.output == "Out14-3-13")
    text_13 = (pilot.folder / shown_13.layout).read_text(encoding="ascii")
    wrong_13 = text_13.replace("p: {analysis: An_CIBIC_W08_Cmh",
                               "p: {analysis: An_CIBIC_W16_Cmh", 1)
    assert wrong_13 != text_13
    week16 = Efficacy(**{**cibic.__dict__, "layouts": {
        **cibic.layouts, "Out14-3-13": layouts.parse(yaml.safe_load(wrong_13), "Out14-3-13")}})

    def spelled(name: str, text: str) -> str:
        """H1: a template whose format specs give `text` for any value of the part."""
        return "".join("{" + name + ":" + character + "<1.0}" for character in text)

    planted = {
        "a p-value of the CSR changed (0.2727 to 0.2737)":
            lambda: efficacy_problems(cibic, cibic.gold, tables=tables),
        "an other_build proof that names the analysis at Week 24 itself":
            lambda: efficacy_problems(adas, adas.gold, entries=replaced(
                adas, "Out14-3-11", 0, dict(entries_11[0], proof={
                    "kind": "other_build", "analyses": {
                        "An_ADAS_MMRM_LSM": "An_ADAS_MMRM_LSM"}}))),
        "the proof of '-0.0' without the sign kept":
            lambda: efficacy_problems(adas, adas.gold, entries=replaced(
                adas, "Out14-3-11", signed, dict(entries_11[signed], proof={
                    k: v for k, v in entries_11[signed]["proof"].items() if k != "display"}))),
        "a count of 0 proved by another pattern, not by the template":
            lambda: efficacy_problems(cibic, cibic.gold, entries=replaced(
                cibic, "Out14-3-13", zero, dict(cibic.entries["Out14-3-13"][zero], proof={
                    "kind": "other_pattern", "patterns": {"n": "X"}}))),
        "an exception of 14-3.13 left out":
            lambda: efficacy_problems(cibic, cibic.gold, entries={
                **cibic.entries, "Out14-3-13": cibic.entries["Out14-3-13"][1:]}),
        "a proof whose template is the CSR's text": lambda: efficacy_problems(
            adas, adas.gold, entries=replaced(adas, "Out14-3-11", 0, dict(
                entries_11[0], proof={"kind": "other_build",
                                      "template": entries_11[0]["csr"]}))),
        "a proof whose template adds text ('{lsm} (0.49)')": lambda: efficacy_problems(
            adas, adas.gold, entries=replaced(adas, "Out14-3-11", 0, dict(
                entries_11[0], proof={"kind": "other_build", "template": "{lsm} (0.49)",
                                      "analyses": entries_11[0]["proof"]["analyses"]}))),
        "an entry that names an unrelated decision (custom:eff-cmh)": lambda: efficacy_problems(
            adas, adas.gold, entries=replaced(adas, "Out14-3-11", 0, dict(
                entries_11[0], decision="custom:eff-cmh"))),
        "a proof whose pattern carries the CSR's text ('X.2727', other_pattern)":
            lambda: efficacy_problems(cibic, cibic.gold, entries=replaced(
                cibic, "Out14-3-13", week8, dict(entries_13[week8], proof={
                    "kind": "other_pattern", "patterns": carried}))),
        "a proof whose pattern carries the CSR's text ('X.2727', other_build)":
            lambda: efficacy_problems(cibic, cibic.gold, entries=replaced(
                cibic, "Out14-3-13", week8, dict(entries_13[week8], proof={
                    "kind": "other_build", "patterns": carried}))),
        "gold's week 8 p-value is week 16's, proved by a pattern that carries the CSR's text":
            lambda: efficacy_problems(week16, cibic.gold, entries=replaced(
                cibic, "Out14-3-13", week8, dict(entries_13[week8], proof={
                    "kind": "other_pattern", "patterns": carried}))),
        "a proof of 14-3.11 whose pattern carries the CSR's text ('X.X (0.49)')":
            lambda: efficacy_problems(adas, adas.gold, entries=replaced(
                adas, "Out14-3-11", 0, dict(entries_11[0], proof={
                    "kind": "other_build", "template": "{lsm}",
                    "analyses": entries_11[0]["proof"]["analyses"],
                    "patterns": {"lsm": "X.X (0.49)"}}))),
        "gold's week 8 p-value is week 16's, proved by a template whose format specs spell "
        "the CSR's text": lambda: efficacy_problems(week16, cibic.gold, entries=replaced(
            cibic, "Out14-3-13", week8, dict(entries_13[week8], proof={
                "kind": "other_build", "template": spelled("p", entries_13[week8]["csr"])}))),
        "a proof of 14-3.11 whose template's format specs spell the CSR's text":
            lambda: efficacy_problems(adas, adas.gold, entries=replaced(
                adas, "Out14-3-11", 0, dict(entries_11[0], proof={
                    "kind": "other_build",
                    "template": spelled("lsm", entries_11[0]["csr"])}))),
    }
    # Review of real-5b, K1 (the owner's answer of 2026-11-20): gold's CMH of week 8 without
    # its strata, proved by an other analysis with them. The two differ only in an option of
    # custom:eff-cmh, so before K1 the proof held.
    unstratified = copy.deepcopy(cibic.event.data)
    gold_cmh = next(a for a in unstratified["analyses"] if a["id"] == "An_CIBIC_W08_Cmh")
    unstratified["analyses"].append(dict(copy.deepcopy(gold_cmh), id="An_CIBIC_W08_Cmh_Site",
                                         name=gold_cmh["name"] + ", by pooled site group"))
    gold_cmh["programmingCode"]["parameters"] = [
        p for p in gold_cmh["programmingCode"]["parameters"] if p["name"] != "strata"]
    unstratified_rows = efficacy_rows(pilot, cibic, unstratified, tmp_path / "k1")
    by_site = replaced(cibic, "Out14-3-13", week8, dict(
        entries_13[week8], decision=["custom:eff-cmh", "custom:eff-cibic-display"],
        proof={"kind": "other_build", "patterns": {"p": "X.XXXX"},
               "analyses": {"An_CIBIC_W08_Cmh": "An_CIBIC_W08_Cmh_Site"}}))
    k1 = "gold's week 8 CMH without its strata, proved by the analysis with them (K1)"
    planted[k1] = lambda: efficacy_problems(cibic, unstratified_rows, ars.index(unstratified),
                                            entries=by_site)
    for name, check in planted.items():
        found = check()
        _seen(name, found, problems)
        if name == k1 and not any("an option whose values are columns" in p for p in found):
            problems.append(f"{name}: not seen by the rule of K1")
    return problems


def d12_cmh_engines(pilot: Pilot, tmp_path) -> list[str]:
    """Rule R11 for CMH: a defect in the R engine's input alone must show as a disagreement."""
    eff = efficacy_5b(pilot)[CIBIC]

    def engines(data: dict, r_data: dict, work: Path) -> tuple[list[str], list]:
        event, r_event = ars.index(data), ars.index(r_data)
        bound = ars.bind(event, pilot.registry, eff.spec.binding)
        r_bound = ars.bind(r_event, pilot.registry, eff.spec.binding)
        wanted = ars.columns(event, eff.spec.subject_key)
        for dataset, names in ars.columns(r_event, eff.spec.subject_key).items():
            wanted[dataset] = sorted({*wanted.get(dataset, []), *names})
        tables = ard.load_tables(pilot.folder / build.ADAM, wanted)
        python = ard.run(event, pilot.registry, bound, tables, eff.spec.subject_key)
        work.mkdir(parents=True, exist_ok=True)
        path = work / "event.json"
        path.write_text(json.dumps(r_data), encoding="ascii")
        other, _, _ = rengine.run(pilot.root, work, path, registry.json_path(pilot.root),
                                  r_bound, tables, eff.spec.subject_key)
        lines, disagreements = results.agreement(results.by_id(python), results.by_id(other))
        cmh = [d for d in disagreements if "_Cmh/" in str(d)]
        return lines, cmh

    data = copy.deepcopy(eff.event.data)
    lines, found = engines(data, data, tmp_path / "control")
    print(f"unchanged: {lines[0]}")
    problems = [f"the engines disagree on the unchanged inputs: {found[:3]}"] if found else []

    def cmh(change):
        return _parameters(copy.deepcopy(eff.event.data), ("Cmh",), change, prefix="An_CIBIC")

    planted = {
        "general association": cmh(lambda ps: [dict(p, value=["general_association"])
                                               if p["name"] == "statistic" else p
                                               for p in ps]),
        "no strata": cmh(lambda ps: [p for p in ps if p["name"] != "strata"]),
        "rank scores": cmh(lambda ps: [dict(p, value=["rank"]) if p["name"] == "scores" else p
                                       for p in ps]),
        # Not an option of the test, so the stamps stay the same and the values differ.
        "week 24 with the observed records only, without LOCF": _with_subset(
            copy.deepcopy(eff.event.data), "DS_CIBIC_W24", lambda clauses: [
                *clauses, {"level": 2, "order": len(clauses) + 1, "condition": {
                    "dataset": "ADQSCIBC", "variable": "DTYPE", "comparator": "EQ",
                    "value": [""]}}]),
    }
    for number, (name, r_data) in enumerate(planted.items(), start=1):
        _, found = engines(data, r_data, tmp_path / f"planted{number}")
        print(f"R engine alone, {name}: {len(found)} CMH results disagree")
        if not found:
            problems.append(f"{name}, in the R engine alone: the engines are said to agree")
    return problems


# ---- issue #31: the review page (ADR-022) -------------------------------------------------

# The outputs the acceptance of issue #31 names: the demographics and AE tables of the pilot.
REVIEWED = ("Out14-1-1", "Out14-3-1-1", "Out14-3-2-1")


def _linked_build(pilot: Pilot, tmp_path: Path) -> Path:
    """A build that is the pilot's but for its graph, which is a copy: the rest is linked."""
    work = tmp_path / "linked" / KIT
    (work / "gold").mkdir(parents=True)
    for item in pilot.folder.iterdir():
        if item.name != "gold":
            (work / item.name).symlink_to(item)
    for item in (pilot.folder / "gold").iterdir():
        if item.name != "graph":
            (work / "gold" / item.name).symlink_to(item)
    shutil.copytree(pilot.folder / build.GRAPH, work / build.GRAPH)
    return work


def d13_review(pilot: Pilot, tmp_path) -> list[str]:
    """The review page of the pilot and the acceptance of issue #31: they hold on the build,
    and each defect planted in the page, the review or the graph files is seen."""
    from unittest import mock

    from specfirst.viewer import check as checks
    from specfirst.viewer import model, page

    none = tmp_path / "no-recompute"
    review = model.load(pilot.root, KIT, pilot.folder, recompute=none)
    text = page.html(review)
    problems = [f"the unchanged page: {p}" for p in checks.page_problems(text, review)[:3]]
    lines, found = checks.acceptance(review, text, REVIEWED)
    for line in lines:
        print(line)
    problems += [f"the unchanged acceptance: {p}" for p in found[:3]]
    if page.html(model.load(pilot.root, KIT, pilot.folder, recompute=none)) != text:
        problems.append("the page of the same build is not the same twice")
    cell = sorted(c.id for c in review.cells.values() if c.output == "Out14-3-2-1")[0]
    record = sorted(review.decisions)[0]
    entry = next(line.key for line in review.sheet if line.kind == "catalog entry")

    def row_gone(key: str) -> str:
        """The page without the row of the sheet of a key: planted in the page (F3)."""
        anchor = html.escape("s-" + key.replace(" ", "_"))
        row = f'<tr class="decision" id="{anchor}" data-key="{html.escape(key)}">'
        assert row in text, row
        return text.replace(row, "<tr>")

    # A record that binds a column the TEAE counts read, through the columns it derives from
    # (ADAE.ASTDT, from which TRTEMFL derives): its block is taken out of every panel.
    teae = next(view for view in review.analyses.values()
                if view.id == "An07_01_TEAE_Summ_ByTrt")
    upstream = next(key for key, bound, read in teae.column_decisions if bound != read)
    no_block = text.replace(f'<li class="decision" data-key="{html.escape(upstream)}">', "<li>")
    # The panels name no SDTM column: the lines "Down to SDTM" are emptied.
    no_sdtm = re.sub(r"Down to SDTM: (<code>[^<]*</code>(, )?)+", "Down to SDTM: none", text)
    chosen = review.decisions[record]
    p4 = {(chosen.id, chosen.unit): model.P4Run(model.UNSEPARATED, chosen.value, "its value")}
    unseparated = model.load(pilot.root, KIT, pilot.folder, recompute=none, p4=p4)
    unseparated_text = page.html(unseparated)
    problems += [f"the page with an unseparated decision: {p}"
                 for p in checks.page_problems(unseparated_text, unseparated)[:3]]
    planted = {
        "a cell without a panel": lambda: checks.acceptance(
            review, text.replace(f'id="c-{cell}"', 'id="c-gone"'), REVIEWED)[1],
        "a script": lambda: checks.page_problems(
            text.replace("</body>", "<script>fetch('x')</script></body>"), review),
        "a handler": lambda: checks.page_problems(
            text.replace('<a class="number"', '<a onmouseover="x()" class="number"', 1), review),
        "a link that leaves the page": lambda: checks.page_problems(
            text.replace('href="#sheet"', 'href="https://example.org/"'), review),
        "a judged edge drawn as proven": lambda: checks.page_problems(text.replace(
            '<li class="citation"><span class="kind judged">',
            '<li class="citation"><span class="kind executed">', 1), review),
        "an unseparated decision drawn as proven": lambda: checks.page_problems(
            unseparated_text.replace("kind unseparated", "kind static"), unseparated),
        "a decision left off the sheet": lambda: checks.acceptance(
            review, row_gone(record), REVIEWED)[1],
        "an entry of the catalog left off the sheet": lambda: checks.acceptance(
            review, row_gone(entry), REVIEWED)[1],
        f"the decision {upstream} left off the panels": lambda: [
            p for p in checks.acceptance(review, no_block, REVIEWED)[1]
            if "does not draw the decision" in p],
        "no SDTM column named in the panels": lambda: [
            p for p in checks.acceptance(review, no_sdtm, REVIEWED)[1]
            if "reaches no SDTM column" in p],
    }
    for name, seen in planted.items():
        found = seen()
        print(f"planted, {name}: {len(found)} problems"
              + (f", for example: {found[0][:140]}" if found else ""))
        if not found:
            problems.append(f"{name}: not seen")
    # In the graph files: the derives_from edges of a column the demographics read are lost,
    # and coverage.json still says that it reaches SDTM.
    work = _linked_build(pilot, tmp_path)
    edges_file = work / build.GRAPH / "edges.jsonl"
    kept = [line for line in edges_file.read_text(encoding="ascii").splitlines(keepends=True)
            if not (json.loads(line)["type"] == "derives_from"
                    and json.loads(line)["from"] == "adam:ADSL.AGEGR1")]
    edges_file.write_text("".join(kept), encoding="ascii")
    broken = model.load(pilot.root, KIT, work, recompute=none)
    found = [p for p in checks.acceptance(broken, page.html(broken), REVIEWED)[1]
             if "reaches no SDTM column" in p]
    print(f"planted in the graph files, the derives_from edges of ADSL.AGEGR1 left out: "
          f"{len(found)} cells seen")
    if not found:
        problems.append("a broken path to SDTM in the graph files: not seen")
    # In the exceptions: a difference of display that no cell shows (issue #31, formats).
    # The kit reads several files of exceptions (ADR-044, decision 6), and an entry stands in
    # one of them: the entry is planted in the one file that holds the result set's entries.
    extra = {"result": f"ard:{OVERVIEW}/Mth01_CatVar_Summ_ByGrp_1_n/AnlsGrouping_01_Trt_1",
             "formatted": "65.0", "class": "reference_error",
             "proof": {"kind": "not_its_own_pattern"}}
    real = results.load_formats
    holders: set[str] = set()

    def more(path):
        made = real(path)
        if pilot.spec.id in made:
            made[pilot.spec.id][extra["result"]] = extra
            holders.add(path.name)
        return made

    said: list[str] = []
    with mock.patch.object(results, "load_formats", more):
        passed, _ = build.display_checks(pilot.root, KIT, pilot.folder, said.append)
    print(f"planted in the exceptions ({', '.join(sorted(holders))}), a difference of display "
          f"no cell shows: passes {passed}")
    if len(holders) != 1:
        problems.append(f"an entry of formats that is no difference: planted in {len(holders)} "
                        "files of the exceptions, not in one")
    elif passed or not any("no cell of a built grid" in line for line in said):
        problems.append("an entry of formats that is no difference: not seen")
    # In the exceptions: the entries of differences that cells show, under a misspelt result
    # set (the review of issue #31, F5), in the one file that holds them.
    holders = set()

    def misspelt(path):
        made = real(path)
        if pilot.spec.id in made:
            made[pilot.spec.id[:-1]] = made.pop(pilot.spec.id)
            holders.add(path.name)
        return made

    said = []
    with mock.patch.object(results, "load_formats", misspelt):
        passed, _ = build.display_checks(pilot.root, KIT, pilot.folder, said.append)
    print(f"planted in the exceptions ({', '.join(sorted(holders))}), a difference of display "
          f"under {pilot.spec.id[:-1]}: passes {passed}")
    if len(holders) != 1:
        problems.append(f"an entry of formats under a misspelt result set: planted in "
                        f"{len(holders)} files of the exceptions, not in one")
    elif passed or not any("which is no result set of the kit" in line for line in said):
        problems.append("an entry of formats under a misspelt result set: not seen")
    return problems


# ---- real-3: the vital signs (the block kind by_groups, the columns per group) -----------

VITAL_SIGNS = ("Out14-3-3-1a", "Out14-3-3-1b")


def d14_vital_signs(pilot: Pilot, tmp_path) -> list[str]:
    """The two grids of the vital signs, held as the gate holds them: every cell against the
    example's formatted values (with the kit's differences of display), the mock shell
    against the example's table shell, and the counts of the gate (no result without a
    formatted value). Planted in the layouts, each must fail: the observed value and the
    change exchanged between their columns, the change shown at baseline, the minimum and
    the maximum under XX.X, the median above the mean, a visit left out; and (the review
    of real-3, F2) Q1 and Q3 exchanged in their cell, the minimum and the maximum
    exchanged, the mean in the row of the median, the n and the minimum exchanged between
    their rows, the changes above the observed values, two parameters exchanged by their
    labels. Planted in the kit's entries: a minimum proven to lie on a half, a median at a
    half of another class or without its entry. The rounding rule half_even must change
    the grid (results lie on a half). What the shell cannot show is printed, not counted:
    the heading of the change rows of the vertical layout stands against a placeholder
    ("< Visit n Change from Baseline >")."""
    from specfirst.machine import shells

    kit = kits.load_kit(pilot.root, KIT)
    formats = kitexceptions.formats(pilot.folder, kit.exceptions).get(pilot.spec.id, {})
    _, _, _, classes = _display(pilot)
    event, rows = pilot.reference, pilot.gold
    problems: list[str] = []

    def judged(output: str, change=None) -> list[str]:
        """What the gate would say of the output's grid with a changed layout."""
        shown = next(d for d in pilot.spec.displays if d.output == output)
        with open(pilot.folder / shown.layout, encoding="ascii") as handle:
            data = yaml.safe_load(handle)
        if change:
            change(data)
        spec = layouts.parse(data)
        try:
            made = grid.build(event, spec, rows)
            found = grid.compare_reference(event, spec, made, rows, classes, formats)
            said = list(found.problems)
            said += shells.compare(grid.shell(event, spec),
                                   shells.read(pilot.folder / shown.shell)).problems
        except grid.GridError as error:
            return [f"refused: {error}"]
        if found.no_reference:
            said.append(f"{len(found.no_reference)} results without a formatted value; the gate "
                        "asks for none")
        if (found.cells, found.results) != _gate_counts(output):
            said.append(f"{found.cells} cells show {found.results} results; the gate asks for "
                        f"{_gate_counts(output)}")
        return said

    for output in VITAL_SIGNS:
        said = judged(output)
        print(f"{output}, unchanged: {len(said)} problems")
        problems += [f"{output}, unchanged: {p}" for p in said[:3]]

    def by_groups(data: dict) -> dict:
        return next(block for block in data["rows"] if block["kind"] == "by_groups")

    def exchanged(data: dict) -> None:
        shown = by_groups(data)["analyses"]
        shown[0]["column"], shown[1]["column"] = shown[1]["column"], shown[0]["column"]

    def statistic(name: str, **changed):
        def change(data: dict) -> None:
            for row in by_groups(data)["rows"]:
                if row["label"] == name:
                    for part in row["parts"].values():
                        part.update(changed)
        return change

    def median_first(data: dict) -> None:
        listed = by_groups(data)["rows"]
        listed[1], listed[2] = listed[2], listed[1]

    def without_week_2(data: dict) -> None:
        for item in by_groups(data)["analyses"]:
            item["skip"] = [*item.get("skip", []), "AnlsGrouping_09_Visit_02"]

    def swapped(name: str, first: str, second: str):
        """The operations of two parts of a statistic row exchanged (F2 of the review of
        real-3: the two parts have one mask)."""
        def change(data: dict) -> None:
            for row in by_groups(data)["rows"]:
                if row["label"] == name:
                    parts = row["parts"]
                    parts[first]["operation"], parts[second]["operation"] = (
                        parts[second]["operation"], parts[first]["operation"])
        return change

    def across_rows(data: dict) -> None:
        """The n in the row "Min, Max" and the minimum in the row "n"."""
        rows = {row["label"]: row for row in by_groups(data)["rows"]}
        rows["n"]["parts"]["n"]["operation"], rows["Min, Max"]["parts"]["min"]["operation"] = (
            rows["Min, Max"]["parts"]["min"]["operation"], rows["n"]["parts"]["n"]["operation"])

    def mean_as_median(data: dict) -> None:
        rows = {row["label"]: row for row in by_groups(data)["rows"]}
        rows["Median"]["parts"]["median"]["operation"] = \
            rows["Mean (SD)"]["parts"]["mean"]["operation"]

    def changes_first(data: dict) -> None:
        shown = by_groups(data)["analyses"]
        shown.reverse()

    def parameters_exchanged(data: dict) -> None:
        by_groups(data)["labels"] = {
            "AnlsGrouping_08_Param_1": "Diastolic Blood Pressure (mmHg)",
            "AnlsGrouping_08_Param_2": "Systolic Blood Pressure (mmHg)"}

    planted = {
        ("Out14-3-3-1a", "the observed value and the change exchanged between their columns"):
            exchanged,
        ("Out14-3-3-1a", "Q1 and Q3 exchanged in their cell"): swapped("Q1, Q3", "q1", "q3"),
        ("Out14-3-3-1b", "the minimum and the maximum exchanged in their cell"):
            swapped("Min, Max", "min", "max"),
        ("Out14-3-3-1a", "the mean in the row of the median"): mean_as_median,
        ("Out14-3-3-1b", "the n and the minimum exchanged between their rows"): across_rows,
        ("Out14-3-3-1b", "the rows of the changes above those of the observed values"):
            changes_first,
        ("Out14-3-3-1a", "the sections of two parameters exchanged by labels"):
            parameters_exchanged,
        ("Out14-3-3-1a", "the change shown at baseline"):
            lambda d: by_groups(d)["analyses"][1].pop("skip"),
        ("Out14-3-3-1b", "the change shown at baseline"):
            lambda d: by_groups(d)["analyses"][1].pop("skip"),
        ("Out14-3-3-1a", "the minimum and the maximum under XX.X"):
            statistic("Min, Max", pattern="XX.X"),
        ("Out14-3-3-1b", "the minimum and the maximum under XX.X"):
            statistic("Min, Max", pattern="XX.X"),
        ("Out14-3-3-1a", "the median above the mean"): median_first,
        ("Out14-3-3-1b", "the median above the mean"): median_first,
        ("Out14-3-3-1a", "Week 2 left out"): without_week_2,
        ("Out14-3-3-1b", "Week 2 left out"): without_week_2,
    }
    for (output, name), change in planted.items():
        said = judged(output, change)
        print(f"{output}, {name}: {len(said)} problems"
              + (f", for example: {said[0][:140]}" if said else ""))
        if not said:
            problems.append(f"{output}, {name}: passes")
    # The differences of display, planted in the kit's entries: a minimum proven to lie on a
    # half; a median at a half classed as an error of the reference; a median whose entry
    # is left out.
    given = dict(formats)
    minimum = next(key for key, entry in formats.items()
                   if "_7_Min/" in key and entry["proof"]["kind"] == "not_its_own_pattern")
    median = next(key for key, entry in formats.items()
                  if entry["proof"]["kind"] == "half_in_floating_error")
    for name, changed in {
        "a minimum proven to lie on a half": {
            # The class the proof asks for, so that only its numbers can refuse it (the
            # review of real-3, pass 2, G3).
            **given, minimum: dict(given[minimum], proof={"kind": "half_in_floating_error"},
                                   **{"class": "rule_choice"})},
        "a median at a half classed reference_error": {
            **given, median: dict(given[median], **{"class": "reference_error"})},
        "a median at a half without its entry": {
            key: entry for key, entry in given.items() if key != median},
    }.items():
        formats = changed
        said = judged("Out14-3-3-1a")
        print(f"Out14-3-3-1a, {name}: {len(said)} problems"
              + (f", for example: {said[0][:140]}" if said else ""))
        if not said:
            problems.append(f"Out14-3-3-1a, {name}: passes")
    formats = given
    # The rounding rule (F6 of the review of real-3): results of the vital signs that lie
    # exactly on a half at their displayed decimals tell half away from zero from half to
    # even; the grid built with the other rule must differ from the example.
    from unittest import mock

    shown_spec = layouts.read(pilot.folder / next(
        d for d in pilot.spec.displays if d.output == "Out14-3-3-1a").layout)
    on_a_half = sorted({item.ard for row in grid.plan(event, shown_spec, rows).rows
                        for cell in row.cells for item in cell.shown
                        if _on_a_half(rows[item.ard]["raw_value"], item.pattern)})
    real = methods.pattern_text

    def half_even(value, pattern, mock=False, rounding="half_away_from_zero",
                  zero_sign="dropped"):
        return real(value, pattern, mock, "half_even", zero_sign)

    with mock.patch.object(methods, "pattern_text", half_even):
        said = judged("Out14-3-3-1a")
    print(f"Out14-3-3-1a: results that lie exactly on a half at their displayed decimals: "
          f"{len(on_a_half)}; with the rounding rule half_even: {len(said)} problems"
          + (f", for example: {said[0][:140]}" if said else ""))
    if not on_a_half or not said:
        problems.append("Out14-3-3-1a, the rounding rule half_even: passes")
    said = judged("Out14-3-3-1b", lambda d: by_groups(d)["analyses"][1].update(
        heading="{group}"))
    print(f"not separable by the shell: Out14-3-3-1b, the change rows under the visit alone: "
          f"{len(said)} problems (the shell has a placeholder there)")
    return problems


# ---- issue #43 (ADR-032): the texts of the five outputs, and the whole page -------------

ANCOVA_OUTPUT, CIBIC_OUTPUT = "Out14-3-01", "Out14-3-13"


def _compared(eff: Efficacy, output: str, data: dict | None = None, table: dict | None = None,
              texts: list[dict] | None = None, entries: list[dict] | None = None):
    """One output against its CSR table, as the gate compares it: cells and texts."""
    event = eff.event if data is None else ars.index(data)
    assert event.problems == []
    layout = eff.layouts[output]
    made = grid.build(event, layout, eff.gold)
    return build.csr_against(
        made, eff.tables[output] if table is None else table, event, layout, eff.gold,
        eff.entries.get(output, []) if entries is None else entries, eff.decisions,
        (eff.texts or {}).get(output, []) if texts is None else texts, arms=eff.arms)


def _footnote(data: dict, name: str, change) -> dict:
    for section in data["globalDisplaySections"]:
        for part in section["subSections"]:
            if part["id"] == name:
                part["text"] = change(part["text"])
                return data
    raise AssertionError(f"no footnote {name}")


def _sections(data: dict, output: str, kind: str) -> list[dict]:
    display = next(o for o in data["outputs"] if o["id"] == output)["displays"][0]["display"]
    return next(s for s in display["displaySections"]
                if s["sectionType"] == kind)["orderedSubSections"]


def d15_texts(pilot: Pilot, tmp_path) -> list[str]:
    """Defects planted in the texts of the outputs with a CSR reference (issue #43): each
    must fail the comparison the gate makes, with the part and the fact that differs."""
    from specfirst.machine import csr

    first, second = efficacy(pilot), efficacy_5b(pilot)[CIBIC]
    five = {**dict.fromkeys(first.layouts, first), CIBIC_OUTPUT: second}
    problems: list[str] = []
    for output, eff in sorted(five.items()):
        compared = _compared(eff, output)
        status = compared.by_status()
        print(f"unchanged, {output}: {len(compared.texts)} texts, {status['identical']} "
              f"identical, {status['accepted']} accepted {compared.by_entry()}, "
              f"{status['differs']} differ, {len(compared.texts_classified)} classified; "
              f"{len(compared.problems)} problems")
        problems += [f"unchanged, {output}: {problem}" for problem in compared.problems]
        if status["differs"] != len(compared.texts_classified):
            problems.append(f"unchanged, {output}: a text differs without a class")
    if problems:
        return problems

    def planted(name: str, wanted: str, eff: Efficacy = first, output: str = ANCOVA_OUTPUT,
                **changes) -> None:
        found = [p for p in _compared(eff, output, **changes).problems if wanted in p]
        _seen(name, found, problems)

    def event(change) -> dict:
        data = copy.deepcopy(first.event.data)
        change(data)
        return data

    # In our reporting event: what the output says, changed in one fact.
    planted("a footnote that names another method", "footnote 1: differs from the CSR (method)",
            data=event(lambda d: _footnote(d, "Fn_ANCOVA_1",
                                           lambda text: text.replace("ANCOVA", "ANOVA"))))
    planted("a footnote that names another analysis set",
            "footnote 1: differs from the CSR (analysis_set)",
            data=event(lambda d: _footnote(d, "Fn_ANCOVA_1",
                                           lambda text: text + " Safety population.")))
    planted("a footnote with another number", "footnote 3: differs from the CSR (number)",
            data=event(lambda d: _footnote(d, "Fn_ANCOVA_3",
                                           lambda text: text + " The level is 0.05.")))
    # The review of issue #43, pass 2: a fact in a form the rules first did not read (F12
    # to F14).

    planted("a footnote naming another analysis set after a colon",
            "footnote 1: differs from the CSR (analysis_set)",
            data=event(lambda d: _footnote(d, "Fn_ANCOVA_1",
                                           lambda text: text + " Analysis population: Safety.")))
    planted("a footnote naming a method in the possessive",
            "footnote 3: differs from the CSR (method)",
            data=event(lambda d: _footnote(d, "Fn_ANCOVA_3",
                                           lambda text: text + " Adjusted by Dunnett's test.")))
    planted("a footnote left out", "the grid has 2 footnotes, the CSR 3",
            data=event(lambda d: _sections(d, ANCOVA_OUTPUT, "Footnote").pop()))

    def title(data: dict) -> None:
        part = _sections(data, ANCOVA_OUTPUT, "Title")[1]["subSection"]
        assert "Week 24" in part["text"]
        part["text"] = part["text"].replace("Week 24", "Week 16")

    planted("another week in a title", "title 2: differs from the CSR", data=event(title))

    def other_set(data: dict) -> None:
        data["analysisSets"][0]["name"] = "Safety population"

    planted("another analysis set behind the cells",
            "population: differs from the CSR (analysis_set)", data=event(other_set))

    def dose(data: dict) -> None:
        grouping = next(g for g in data["analysisGroupings"]
                        if g["id"] == first.layouts[ANCOVA_OUTPUT].grouping)
        grouping["groups"][1]["name"] += " 54 mg"

    planted("a dose in a column label", "column 2: differs from the CSR (dose)",
            data=event(dose))

    # In the reference: what the CSR says, changed in one fact.
    def table(change) -> dict:
        made = copy.deepcopy(first.tables[ANCOVA_OUTPUT])
        change(made)
        return made

    planted("another population line in the CSR",
            "population: differs from the CSR (analysis_set)",
            table=table(lambda made: made.update(population="Safety")))

    def other_method(made: dict) -> None:
        assert "ANCOVA" in made["footnotes"][0]
        made["footnotes"][0] = made["footnotes"][0].replace("ANCOVA", "ANOVA").replace(
            "covariance", "variance")

    planted("another method in a footnote of the CSR",
            "footnote 1: differs from the CSR (method)", table=table(other_method))

    def other_dose(made: dict) -> None:
        made["columns"][0]["label"] += " 5 mg"

    planted("a dose in a column label of the CSR", "column 1: differs from the CSR (dose)",
            table=table(other_dose))

    # The same number in both footnotes, without its sign in ours (review of issue #43,
    # pass 2, F12).
    def threshold(made: dict) -> None:
        made["footnotes"][2] += " Responders: change <=-4."

    planted("a footnote with a number without its sign",
            "footnote 3: differs from the CSR (number)", table=table(threshold),
            data=event(lambda d: _footnote(d, "Fn_ANCOVA_3",
                                           lambda text: text + " Responders: change <=4.")))

    # Review of issue #43, pass 3: a plus-minus in ASCII (F18), a qualifier apart from its
    # set (F19), a bound in words (the marks and words `marks_of` compares).
    def margin(made: dict) -> None:
        made["footnotes"][0] += " Margin: +/-0.5."

    planted("a footnote with a minus where the CSR's has a plus-minus",
            "footnote 1: differs from the CSR (number)", table=table(margin),
            data=event(lambda d: _footnote(d, "Fn_ANCOVA_1",
                                           lambda text: text + " Margin: -0.5.")))

    def evaluable(made: dict) -> None:
        made["footnotes"][0] += " Analysis on subjects evaluable for safety."

    planted("a footnote naming a qualifier of a set apart from its name",
            "footnote 1: differs from the CSR (analysis_set)", table=table(evaluable),
            data=event(lambda d: _footnote(
                d, "Fn_ANCOVA_1", lambda text: text + " Analysis on the safety population.")))

    def bound(made: dict) -> None:
        made["footnotes"][2] += " Responders: p less than 0.05."

    planted("a footnote with another bound in words",
            "footnote 3: differs from the CSR (mark)", table=table(bound),
            data=event(lambda d: _footnote(
                d, "Fn_ANCOVA_3", lambda text: text + " Responders: p greater than 0.05.")))

    # Review of issue #43, pass 4, F23: the words of a bound in another order around the
    # same number (the numbers, marks and words in one sequence).
    def at_least(made: dict) -> None:
        made["footnotes"][2] += " Responders: an improvement of 4 points or more."

    planted("a footnote with a bound around another side of its number",
            "footnote 3: differs from the CSR (mark)", table=table(at_least),
            data=event(lambda d: _footnote(
                d, "Fn_ANCOVA_3",
                lambda text: text + " Responders: an improvement of more than 4 points.")))

    # Review of issue #43, pass 6, F32: a qualifier of a set alone is no fact the rule of
    # `footnote_reworded` can hold; each footnote keeps its own marker.
    from specfirst.machine import accepted

    def qualified(text: str, words: str) -> str:
        marker = accepted._MARKER.match(text)
        return (marker.group() if marker else "") + "Secondary analysis: subjects who " + words

    def only_a_qualifier(made: dict) -> None:
        made["footnotes"][2] = qualified(made["footnotes"][2], "completed the study.")

    planted("a footnote of a qualifier of a set and other words",
            "footnote 3: differs from the CSR (text)", table=table(only_a_qualifier),
            data=event(lambda d: _footnote(
                d, "Fn_ANCOVA_3", lambda text: qualified(text, "discontinued early."))))

    # In the exceptions: the one entry of `texts`, for footnote [1] of Table 14-3.13.
    [entry] = second.texts[CIBIC_OUTPUT]
    no_class = "footnote 1: differs from the CSR (method): a difference with no class"
    does_not_hold = "footnote 1: differs from the CSR (method): the proof does not hold: "
    other = next(name for name, record in sorted(second.decisions.items())
                 if not set(record.get("binds") or []) & set(
                     second.decisions[entry["decision"]]["binds"])
                 and str(name).startswith("custom:eff-mmrm"))
    for name, wanted, changes in (
            ("the entry left out", no_class, {"texts": []}),
            ("the entry for another text of the CSR",
             does_not_hold + "the entry is for another text of the CSR (csr_sha256)",
             {"texts": [{**entry, "csr_sha256": csr.text_sha256("another footnote")}]}),
            ("the entry for a decision that binds no cell of the grid",
             f"{other} binds no analysis of a cell of the grid nor its method",
             {"texts": [{**entry, "decision": other}]}),
            ("the entry for a decision that is no record", "no decision record custom:none",
             {"texts": [{**entry, "decision": "custom:none"}]}),
            ("the entry of another class", "cells_reproduced proves a reference_error",
             {"texts": [{**entry, "class": "rule_choice"}]}),
            ("the p-values of the footnote without their entries",
             "differs from the CSR by more than its display",
             {"entries": [item for item in second.entries[CIBIC_OUTPUT]
                          if not item["cell"].endswith("/c4")]}),
            ("an entry for a text that does not differ",
             "title 1: an exception for a text that does not differ",
             {"texts": [entry, {**entry, "part": "title 1"}]})):
        planted(name, wanted, second, CIBIC_OUTPUT, **changes)
    planted("an entry for a footnote the catalogue accepts",
            "footnote 2: an exception for a text that does not differ",
            texts=[{**entry, "part": "footnote 2"}])

    # Our footnote changed under the entry (review of issue #43, F1): the entry was made
    # for our text as it was, and holds no more, whatever the new text says.
    def ours(change) -> dict:
        data = copy.deepcopy(second.event.data)
        _footnote(data, "Fn_CIBIC_1", change)
        return data

    for name, change in (
            ("our footnote naming Fisher's exact test",
             lambda text: text.replace("Cochran-Mantel-Haenszel test of row mean scores",
                                       "Fisher's exact test")),
            ("our footnote naming the CMH test of general association",
             lambda text: text.replace("row mean scores", "general association")),
            ("our footnote with a level", lambda text: text + " The level is 0.01."),
            ("our footnote with a week", lambda text: text + " At Week 8.")):
        planted(name, "the entry is for another text of ours (ours_sha256)", second,
                CIBIC_OUTPUT, data=ours(change))
    # The entry made again for our footnote with a week added (review of issue #43, pass 2,
    # F15): the footnotes then differ in a number too, which the proof does not cover (and
    # so in the sequence of numbers and marks, pass 4, F23).
    week = ours(lambda text: text + " At Week 8.")
    [made] = [text for text in _compared(second, CIBIC_OUTPUT, data=week).texts
              if text.part == "footnote 1"]
    planted("the entry made again for our footnote with a week",
            "differ in more than their method (number, mark)", second, CIBIC_OUTPUT, data=week,
            texts=[{**entry, "ours_sha256": csr.text_sha256(made.ours)}])
    return problems


def _references(pilot: Pilot) -> list[tuple[kits.Display, Path]]:
    kit = kits.load_kit(pilot.root, KIT)
    return [(display, pilot.folder / display.reference.file)
            for spec in kit.results for display in spec.displays if display.reference is not None]


def _pages_read(display: kits.Display, pdf: Path) -> tuple[list[tuple[int, str, dict]], dict]:
    """Each page of a reference as the check reads it (`references.read`): its text and its
    grid, by the reader of format 1 (one page, no reading) or by the wide reader of format 2
    (its pages, or a reading; ADR-044); and the whole grid made of them, as the check makes
    it."""
    from specfirst.machine import csrparse

    reference = display.reference
    reading = reference.reading_dict()
    if reference.last is None and reading is None:
        text = csrparse.page_text(pdf, reference.page)
        made = csrparse.parse(text, reference.table)
        return [(reference.page, text, made)], {**made, "page": reference.page}
    pages = []
    for page in range(reference.page, (reference.last or reference.page) + 1):
        text = csrparse.printed_text(csrparse.page_boxes(pdf, page))
        pages.append((page, text, csrparse.parse_wide(text, reference.table, reading)))
    return pages, csrparse.join([made for _, _, made in pages], reference.page,
                                dict(reading or {}))


def d16_completeness(pilot: Pilot, tmp_path) -> list[str]:
    """What a parser could drop, dropped from the parsed grid of each page of a CSR table, as
    the check reads it (issue #43): the completeness check must say that the grid is not the
    whole page. A plant counts on the pages where it changes the grid (a page with no footnote
    has none to drop), and each plant must change the grid of one page at least."""
    from specfirst.machine import csrparse, references

    problems: list[str] = []
    found: dict[str, list[str]] = {}
    planted_on: Counter = Counter()

    def planted(name: str, text: str, made: dict, other: dict, wanted: str) -> None:
        if other == made:
            return
        planted_on[name] += 1
        seen = [p for p in csrparse.completeness(text, other) if wanted in p]
        found.setdefault(name, [])
        found[name] += seen
        if not seen:
            problems.append(f"{name}: not seen on CSR Table {made['table']}")

    def column(other: dict) -> None:
        other["columns"].pop()
        for line in other["lines"]:
            if line["cells"] is not None:
                line["cells"].pop()

    plants = (
        ("the last column dropped", column),
        ("a line of the body dropped",
         lambda other: other["lines"].pop(len(other["lines"]) // 2)),
        ("a footnote dropped", lambda other: other.update(footnotes=other["footnotes"][:-1])),
        ("the population line dropped", lambda other: other.update(population=None)),
        ("the source line dropped", lambda other: other.update(source=None)),
        ("a title read twice", lambda other: other["titles"].extend(other["titles"][-1:])))
    missing, twice = "are in no field of the parsed grid", "or stand in two fields"
    count = 0
    for display, pdf in _references(pilot):
        reference = display.reference
        pages, whole = _pages_read(display, pdf)
        unchanged = whole == references.read(pdf, reference)
        for page, text, made in pages:
            count += 1
            words = sum(csrparse.grid_words(made).values())
            left = csrparse.completeness(text, made)
            print(f"unchanged, CSR Table {reference.table} (page {page}): {words} words in "
                  f"the fields of the parsed grid, {len(left)} problems")
            if left or not unchanged:
                problems.append(f"unchanged, CSR Table {reference.table}, page {page}: the "
                                "parsed grid is not the whole page, or not the grid the check "
                                "reads")
                continue
            for name, change in plants:
                other = copy.deepcopy(made)
                change(other)
                planted(name, text, made, other, twice if name == "a title read twice"
                        else missing)
    for name, _ in plants:
        print(f"planted, {name}: changes the grid of {planted_on[name]} of {count} pages, "
              f"seen on {len(found.get(name, []))}")
        if not planted_on[name]:
            problems.append(f"{name}: changes the grid of no page of a reference")
    return problems


# ---- issue #39 (ADR-032): the reference records and the sign-offs ------------------------


def d17_references(pilot: Pilot, tmp_path) -> list[str]:
    """Defects planted in the parsed grids, the records and the sign-offs of the reference
    outputs (issue #39): each must fail the check of the gate."""
    import dataclasses
    import subprocess

    from specfirst.machine import csrparse, references

    kit = kits.load_kit(pilot.root, KIT)
    problems: list[str] = []
    # Each reference read as the check reads it, by its format (references.read, ADR-044).
    tables = {display.output: references.read(pdf, display.reference)
              for display, pdf in _references(pilot)}
    displays = {display.output: display for display, _ in _references(pilot)}
    for output, table in sorted(tables.items()):
        left = references.problems(kit, displays[output], table)
        print(f"unchanged, {output}: grid {csrparse.grid_sha256(table)[:12]}, "
              f"{len(left)} problems")
        problems += [f"unchanged: {problem}" for problem in left]
    signed, by_role, count = references.signoff_problems(pilot.root, kit)
    print(f"unchanged: {len(kit.references)} records, {count} signed off at their present "
          f"grid, by role {by_role}; {len(signed)} problems")
    problems += [f"unchanged: {problem}" for problem in signed]
    if problems:
        return problems

    def record_of(output: str, **changes) -> kits.Kit:
        return dataclasses.replace(kit, references=tuple(
            dataclasses.replace(item, **changes) if item.output == output else item
            for item in kit.references))

    output = CIBIC_OUTPUT
    display, table = displays[output], tables[output]
    # The example of the issue: the parser reads a cell where it read none.
    moved = copy.deepcopy(table)
    line = next(line for line in moved["lines"] if line["cells"] and None in line["cells"])
    line["cells"][line["cells"].index(None)] = "0.1234"
    for name, wanted, arguments in (
            ("a cell of the parsed grid changed",
             f"reference grid of {output} changed (grid ", (kit, display, moved)),
            ("another parser behind the same grid", "the grid is unchanged",
             (record_of(output, parser_sha256="0" * 64), display, table)),
            ("another poppler behind the same grid", "poppler 0.0.0 -> ",
             (record_of(output, poppler="0.0.0"), display, table)),
            ("another source behind the same grid", "the grid is unchanged",
             (record_of(output, sha256="0" * 64), display, table)),
            ("a record of another page", "the grid is unchanged",
             (record_of(output, page=1), display, table)),
            ("the record left out", f"{output} has no reference record",
             (dataclasses.replace(kit, references=tuple(
                 item for item in kit.references if item.output != output)), display, table))):
        _seen(name, [p for p in references.problems(*arguments) if wanted in p], problems)

    # The sign-offs, in a checkout of their own with a history of one commit.
    root = tmp_path / "checkout"
    shutil.copytree(pilot.root / "kits" / KIT, root / "kits" / KIT)
    path = root / "kits" / KIT / kit.signoffs

    def git(*arguments: str) -> None:
        subprocess.run(["git", "-C", str(root), "-c", "user.name=test", "-c",
                        "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
                        *arguments], check=True, capture_output=True,
                       env=references.git_environment(root))

    git("init", "-q")
    git("add", "-A")
    git("commit", "-q", "-m", "the kit")
    committed = path.read_text(encoding="ascii")
    lines = committed.splitlines()
    left, _, _ = references.signoff_problems(root, kit)
    if left:
        return [f"unchanged, in a checkout of its own: {problem}" for problem in left]
    first = json.loads(lines[0])
    for name, wanted, text in (
            ("an earlier sign-off changed", "is append-only",
             "".join(json.dumps({**first, "compared": "nothing"}, sort_keys=True) + "\n"
                     if number == 0 else line + "\n" for number, line in enumerate(lines))),
            ("an earlier sign-off removed", "is append-only",
             "".join(line + "\n" for line in lines[1:])),
            ("a sign-off by a person's name", "never a person",
             committed + json.dumps({**first, "role": "Jane Doe"}, sort_keys=True) + "\n"),
            ("a sign-off for no reference", "is no output with a reference",
             committed + json.dumps({**first, "reference": "Out0"}, sort_keys=True) + "\n")):
        path.write_text(text, encoding="ascii", newline="\n")
        _seen(name, [p for p in references.signoff_problems(root, kit)[0] if wanted in p],
              problems)
    path.write_text(committed, encoding="ascii", newline="\n")
    # A re-pin that changes a grid: the old sign-off does not sign the new grid.
    repinned = record_of(first["reference"], grid="1" * 64)
    _seen("a re-pinned grid without a new sign-off",
          [p for p in references.signoff_problems(root, repinned)[0]
           if f"{first['reference']}: no sign-off of its present grid" in p], problems)
    # The file moved, with kit.yaml naming the new path, and committed: under another name
    # it would have a history of its own (review of issue #39, F2).
    manifest = root / "kits" / KIT / "kit.yaml"
    text = manifest.read_text(encoding="ascii")
    assert text.count(f"signoffs: {kit.signoffs}\n") == 1
    manifest.write_text(text.replace(f"signoffs: {kit.signoffs}\n",
                                     "signoffs: gold/signed.jsonl\n"),
                        encoding="ascii", newline="\n")
    path.rename(path.with_name("signed.jsonl"))
    git("add", "-A")
    git("commit", "-q", "-m", "the sign-offs under another name")
    _seen("the sign-offs moved to another file",
          [p for p in references.signoff_problems(
              root, dataclasses.replace(kit, signoffs="gold/signed.jsonl"))[0]
           if "never moves" in p], problems)
    return problems


def _gate_counts(output: str) -> tuple[int, int]:
    from specfirst import gates

    cells, results_shown, _ = gates.PILOT_GRIDS[output]
    return cells, results_shown


def _unconfirmed_name(item: dict) -> str:
    return f"rule {item['id']}" if item["kind"] == "rule" else f"{item['id']} ({item['unit']})"


def unconfirmed_changes(found: list[str], pinned: tuple[str, ...] = PILOT_UNCONFIRMED,
                        ) -> list[str]:
    """What the unconfirmed decisions of a build add to the pinned list, and what they
    remove from it, each named."""
    problems = []
    if len(found) != len(set(found)):
        problems.append("the build lists an unconfirmed decision twice: "
                        + ", ".join(sorted(n for n, k in Counter(found).items() if k > 1)))
    added, removed = sorted(set(found) - set(pinned)), sorted(set(pinned) - set(found))
    if added:
        problems.append(f"unconfirmed decisions added, not in the pinned list: "
                        f"{', '.join(added)}")
    if removed:
        problems.append(f"unconfirmed decisions removed, in the pinned list and no longer "
                        f"listed by the build: {', '.join(removed)}")
    return problems


def d18_unconfirmed(pilot: Pilot, tmp_path) -> list[str]:
    """The pilot's unconfirmed decisions, as its build lists them, against the pinned list;
    planted (rule R5), through the functions the build calls: a record nobody confirmed
    added to the kit's records; a record with a confirmed review; both at once, whose
    message names the one added and the one removed."""
    from specfirst.compile import catalog as catalogs

    manifest = json.loads((pilot.folder / build.MANIFEST).read_text(encoding="ascii"))
    listed = manifest.get("unconfirmed", [])
    found = [_unconfirmed_name(item) for item in listed]
    problems = unconfirmed_changes(found)
    print(f"unchanged: the build lists {len(found)} unconfirmed decisions "
          f"({sum(1 for i in listed if i['kind'] == 'decision')} records, "
          f"{sum(1 for i in listed if i['kind'] == 'rule')} rules); "
          f"{len(problems)} problems")
    kit = kits.load_kit(pilot.root, KIT)
    catalog = catalogs.load(catalogs.default_dir(pilot.root, kit.standard[0]))
    # Every decision file of the kit, safety's and efficacy's first: the plants below take
    # two of safety's records (real-4 adds four files; the merge of main f5ccd41f).
    first = [f"gold/decisions/{name}.jsonl" for name in ("safety", "efficacy")]
    records = [json.loads(line)
               for name in [*first, *(n for n in kit.decisions if n not in first)]
               for line in (pilot.root / "kits" / KIT / name).read_text(
                   encoding="ascii").splitlines()]
    rules = [name for name in found if name.startswith("rule ")]

    def through_the_build(changed: list[dict]) -> list[str]:
        proposed, _ = unconfirmed.screen(catalog, changed)
        return [_unconfirmed_name(item) for item in unconfirmed.listed(proposed)] + rules

    if sorted(through_the_build(records)) != sorted(found):
        problems.append("the records of the kit, screened as the build screens them, are not "
                        "the list of its manifest")
    added = dict(records[0], id="tfl.planted.decision", unit="tfl-ae-summary")
    added.pop("review", None)
    confirmed = dict(records[1], review={"state": "confirmed", "by": "clinical-sme"})
    new_name = "tfl.planted.decision (tfl-ae-summary)"
    gone_name = f"{records[1]['id']} ({records[1]['unit']})"
    for what, changed, named in (
            ("a record nobody confirmed added", [*records, added],
             {"added": new_name}),
            ("a record with a confirmed review", [records[0], confirmed, *records[2:]],
             {"removed": gone_name}),
            ("one added and one removed", [records[0], confirmed, *records[2:], added],
             {"added": new_name, "removed": gone_name})):
        said = unconfirmed_changes(through_the_build(changed))
        print(f"planted, {what}: {len(said)} problems: {' / '.join(said) or 'none'}")
        for kind, name in named.items():
            if not any(line.startswith(f"unconfirmed decisions {kind}") and name in line
                       for line in said):
                problems.append(f"planted, {what}: the check does not name {name} as {kind}")
        if len(said) != len(named):
            problems.append(f"planted, {what}: {len(said)} problems, not {len(named)}")
    return problems


CASES = {"D1-arms": d1_arms, "D2-set": d2_set, "D3-quantile": d3_quantile,
         "D4-subset": d4_subset, "D5-engines": d5_engines, "D6-proofs": d6_proofs,
         "D7-display": d7_display, "D8-trace": d8_trace, "D9-efficacy": d9_efficacy,
         "D10-trace-model": d10_trace_model, "D11-efficacy-5b": d11_efficacy_5b,
         "D12-cmh-engines": d12_cmh_engines, "D13-review": d13_review,
         "D14-vital-signs": d14_vital_signs, "D15-texts": d15_texts,
         "D16-completeness": d16_completeness, "D17-references": d17_references,
         "D18-unconfirmed": d18_unconfirmed}


@pytest.mark.parametrize(("standing", "planted", "want"), [
    ([], ["custom:a: another option"], []),
    ([], [], ["decision records, a plant: 0 problems, 0 of them not of custom:a"]),
    ([], ["custom:a: another option", "custom:b: no such element"],
     ["decision records, a plant: 2 problems, 1 of them not of custom:a"]),
    # The gate's run of 2026-12-22: problems that stood without the plant, and with it.
    (["custom:b: no such element"], ["custom:b: no such element"],
     ["decision records, unchanged: 1 problems",
      "decision records, a plant: 1 problems, 1 of them not of custom:a"]),
], ids=["seen", "a plant that does nothing", "a problem of another record",
        "problems without the plant"])
def test_a_plant_counts_by_its_own_record_alone(monkeypatch, standing, planted, want):
    monkeypatch.setattr(sys.modules[__name__], "decision_problems",
                        lambda pilot, change=None, events=None: planted if events else standing)
    assert record_plants(None, {"a plant": ("custom:a", None, {"set": {}})}) == want


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_defects(case, pilot, tmp_path):
    print(f"\n--- {case}")
    problems = CASES[case](pilot, tmp_path)
    assert not problems, "\n".join(problems)
