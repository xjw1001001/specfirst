"""A kit of a generated study (PLAN.md sections 6.4, 6.7 and 8), for the slice of ADR-005.

    <kit>/
      kit.yaml                  the manifest: id, tier, archetype, split, generator,
                                pins, the properties, the SHA-256 of every file
      study.json                the manifest of the generated data (stages S2 to S4)
      inputs/data/sdtm/         the visible SDTM, with its Define-XML
      inputs/house/             the house standard: document, parent specs, templates
      inputs/docs/              protocol.md and sap.md in natural form (document IDs
                                protocol and sap)
      inputs/person/            outputs.yaml and start.yaml: what a person states before
                                the analysis (specfirst.gen.person; issue #51, ADR-031)
      gold/design.yaml  probes.jsonl  truth/     from the generator of the data
      gold/decisions.jsonl      the decision vector: value, status, class, statement,
                                citations, binds, identifiable
      gold/docs/                protocol.md and sap.md in standard form (protocol-standard,
                                sap-standard); natural.json, where every paragraph of the
                                natural form came from
      gold/oracle.yaml          the answers of the oracle; gold/summary.md, one page
      gold/spec/                compiled: adam/ (yamaa specs and their project),
                                ars/reporting-event.json, layout/, compile.json
      gold/resolved/  data/adam/  ars/  ard/  grid/  out/  graph/
                                built on the visible data
      gold/reference/           the hand calculation of the output (P2)
      gold/identifiability.json the matrix of the twin (P4)
      twin/data/sdtm/  twin/truth/      the hidden second dataset
      twin/gold/                its gold: data/adam/, ars/, ard/, grid/, out/, graph/,
                                reference/

Everything is a pure function of the generator version, the catalog, the
house standard, the seed and the split. No file holds a seed, a clock or a
path of the machine it was made on.

The decisions come first (section 6.4, stage S1 before S3; gen-2b,
docs/decisions/ADR-023.md): the decision vector of a kit is drawn from its
design and seed, and the data are generated for it, the probes planted to
separate its decisions (`study.generate` with the vector).

`generate` writes a kit only when it has the properties P2 to P4 and its two
result engines agree. P4 includes: every decision that the output reads is
separated on the twin, unless another decision of the kit makes its
alternatives give the same output on any data of the design that follow
SDTMIG v3.4 and keep the premise its row names (`probes.REACHES`). A kit in
which one is not separated is not written; no other vector is drawn for it.
A kit that cannot be written leaves no folder. `generate_checked` builds the
kit a second time in a process of its own and compares every hash (P1).

Documents (stage S6, specfirst.gen.documents). The tier of the documents of
kit n of a set is `documents.TIER_PLAN`; a kit of its own draws full or
standard from its seed. The natural form comes from the store of model text
(specfirst.gen.natural); the manifest counts its paragraphs by where they
came from, and lists the probes of the visible data and of the twin.

Splits. A set of kits is generated from one seed; kit n has the seed
"<seed>/kit-<n>" and the split `SPLIT_PLAN` gives its place. The seed of a
set with dev or test kits is a secret (section 8): it comes from a file
outside every checkout (`specfirst gen kits --seed-file`). A sealed kit is
generated at exam time, one at a time, with `--split sealed`; only a sealed
kit may have what `decisions.HELD_OUT` names.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import yaml

import specfirst
from specfirst import kitdesign
from specfirst.compile import catalog as catalogs
from specfirst.compile import compiler, versions
from specfirst.compile import house as houses
from specfirst.gen import (
    GENERATOR,
    GENERATOR_M1,
    decisions,
    display,
    documents,
    exact,
    gold,
    person,
    pgfix,
    plant_design,
    present,
    probes,
    reference,
    reference_demog,
    scopes,
    sdtm,
    study,
    verify,
)
from specfirst.gen import design as designs
from specfirst.gen.errors import KitError
from specfirst.gen.rng import Stream, seed_sha256
from specfirst.machine import methods as machine_methods
from specfirst.machine import registry as registries
from specfirst.machine import runner
from specfirst.machine.canonical import sha256_file, write_json

Out = Callable[[str], None]
FORMAT = 1
MANIFEST = "kit.yaml"
SLICE = "ae-summary-first"
APART_ZONE = "Pacific/Kiritimati"
MAX_DESIGNS = 50
# The split of the kits of a set, by their number: four train, three dev, three test.
SPLIT_PLAN = ("train", "train", "train", "train", "dev", "dev", "dev", "test", "test", "test")
IDENTIFIABILITY = "gold/identifiability.json"
REFERENCE = "reference"


def kit_seed(seed: str, number: int) -> str:
    return f"{seed}/kit-{number}"


def split_of(number: int) -> str:
    """The split of kit `number` of a set, counted from 1."""
    return SPLIT_PLAN[(number - 1) % len(SPLIT_PLAN)]


def scenario_of(seed: str, number: int | None) -> int:
    """The scenario of a kit: by its number in a set, or drawn from its seed."""
    count = len(decisions.SCENARIOS)
    if number is not None:
        return (number - 1) % count
    return Stream(seed, "scenario").below(count)


def sample_design(seed: str, label: str, split: str, scenario: dict,
                  scope: str = "ae-summary-first", start: int = 0) -> tuple[dict, int]:
    """The design of a kit, and how many designs were drawn before it.

    A design that cannot carry the scenario of the kit is drawn again, and
    so is a design that an exam holds out, unless the kit is sealed. The
    draws begin at the number `start` (`m1_design` passes over a design).
    """
    for number in range(start, MAX_DESIGNS):
        design = pgfix.sample(seed if number == 0 else f"{seed}/design-{number}", label,
                              scope)
        if not decisions.scenario_fits(scenario, design):
            continue
        if split == "sealed" or not decisions.held_out_design(design):
            return design, number
    raise KitError(f"no design for the scenario after {MAX_DESIGNS} draws")


def draw_values(catalog: catalogs.Catalog, house: houses.House, design: dict, seed: str,
                split: str, given: dict[str, str]) -> dict[str, dict]:
    """Stage S1: the decision vector of a kit, drawn from its design and seed before any
    data exist; `given` fixes the decisions of its scenario."""
    return decisions.sample(catalog, house, design, probes.Parameters.of(design).as_record(),
                            Stream(seed, "decisions", designs.study_id(design), 0),
                            split, given=given)


def unfollowed(values: dict[str, dict]) -> dict[str, dict]:
    """Planted defect (gate gen-2b, rule R5): the vector that the probes of gen-2a were built
    for whatever a kit decided. The count probes then hold for the safety set grouped by
    actual treatment from DM.ACTARM at one decimal, and a planted subject may stop before
    the visits that the kit's analysis set asks for."""
    changed = {**values, "tfl.population": {"rule": "safety"},
               "pop.safety.grouping": {"rule": "actual"},
               "trt.actual.source": {"rule": "dm_actarm"}}
    changed["tfl.percent.format"] = {**values["tfl.percent.format"], "decimals": 1}
    return changed


def _reference_file(kit_dir: Path, which: str, tables: reference.Tables,
                    values: dict[str, dict], arms: list[dict], design: dict) -> Path:
    found = verify.reference_of(scopes.SLICE_OUTPUT, tables, values, arms, design)
    path = kit_dir / gold.PLACES[which][1] / REFERENCE / f"{decisions.OUTPUT_UNIT}.json"
    write_json(path, reference.as_record(found))
    return path


def all_files(kit_dir: Path) -> dict[str, str]:
    """SHA-256 of every file of a kit folder but its manifest, by path."""
    return {path.relative_to(kit_dir).as_posix(): sha256_file(path)
            for path in sorted(kit_dir.rglob("*"))
            if path.is_file() and path.relative_to(kit_dir).as_posix() != MANIFEST}


def read_manifest(kit_dir: Path) -> dict:
    with open(kit_dir / MANIFEST, encoding="ascii") as handle:
        return yaml.safe_load(handle)


def read_decisions(kit_dir: Path) -> list[dict]:
    from specfirst.machine.canonical import read_jsonl

    return read_jsonl(kit_dir / gold.DECISIONS)


def _attempt(root: Path, catalog: catalogs.Catalog, house: houses.House, kit_dir: Path,
             design: dict, values: dict[str, dict], log: list[dict], with_r: bool,
             tier: str, stream: Stream, split: str) -> tuple[dict, list[str], list[str]]:
    """Build one decision vector into the kit folder. Returns what the manifest says of
    the properties (and of the documents), the defects found, and why the vector does not
    fit the data."""
    listed = decisions.vector(catalog, house, design, values)
    records, written = documents.write(catalog, house, design, listed, tier,
                                       decisions.SLICE_UNITS, stream, kit_dir, split=split)
    try:
        compiled = gold.compile_records(catalog, house, records, bind=True)
    except compiler.CompileError as error:
        return {}, ["cannot compile: " + "; ".join(error.problems)], []
    manifest = compiled.manifest()
    binds = {(item["id"], item["unit"]): item["binds"] for item in manifest["decisions"]}
    gold.write_spec(kit_dir / gold.SPEC, compiled)
    arms = gold.arms_of(design, values)
    properties: dict = {}
    reach: dict = {}
    stated, defects = _stated(design, catalog, kit_dir)
    for which in gold.PLACES:
        tables = study.read_tables(kit_dir, which)
        try:
            shown, _, record = gold.build(root, catalog, kit_dir, which, compiled, records, arms,
                                          with_r=with_r)
        except gold.GoldError as error:
            return {}, [f"{which}: cannot be built: {error}"], []
        made = next(iter(shown.grids.values()), None)
        _reference_file(kit_dir, which, tables, values, arms, design)
        differ = verify.p2(tables, values, arms, made, probes.catalog_number(design))
        defects += [f"{which}: P2: {problem}" for problem in differ]
        defects += [f"{which}: {problem}" for problem in verify.shell_problems(kit_dir, which)]
        lines, problems = verify.p3(root, kit_dir, which, records, catalog)
        defects += [f"{which}: P3: {problem}" for problem in problems]
        engines = record.get("engines") or {}
        if with_r and not engines.get("agree"):
            defects += [f"{which}: the engines disagree: {problem}"
                        for problem in engines.get("disagreements", ["no comparison"])]
        cells = sum(len(row["cells"]) for row in made["rows"]) if made else 0
        properties[which] = {
            "subjects": record["datasets"].get("ADSL"), "events": record["datasets"].get("ADAE"),
            "results": record["results"], "cells": cells,
            "cells_equal_to_the_reference": cells - len(differ),
            "engines_agree": bool(engines.get("agree")) if with_r else None,
            "R": record.get("r"),
            "trace": lines[-2] if len(lines) >= 2 else "",
            # The planned arms' warnings of the build (review F4 of catalog-4d1).
            **({"warnings": record["warnings"]} if record.get("warnings") else {}),
            **_consistency(design, catalog, stated, tables, which, defects),
        }
        reach[which] = record["reach"]
    if defects:
        return properties, defects, []
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-kit-"))
    try:
        matrix, problems, unfit = verify.mutate(
            root, catalog, house, kit_dir, "twin", design, records, reach["twin"], log,
            study.read_tables(kit_dir, "twin"), scratch)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    defects += [f"twin: P4: {problem}" for problem in problems]
    write_json(kit_dir / IDENTIFIABILITY, matrix)
    states = verify.identifiable(matrix)
    final = [{**record, "binds": [bind for bind in binds.get((record["id"], record["unit"]), [])
                                  if not bind.startswith("layout:")],
              **({"identifiable": states[(record["id"], record["unit"])]}
                 if (record["id"], record["unit"]) in states else {})}
             for record in records]
    gold.write_decisions(kit_dir, final)
    properties["identifiability"] = matrix["summary"]
    properties["documents"] = written
    return properties, defects, unfit


def generate(root: Path, seed: str, out: Path, split: str = "train", with_r: bool = True,
             say: Out = lambda line: None, number: int | None = None,
             tier: str | None = None, scope: str = SLICE) -> dict:
    """Write one kit into `out` and return its manifest. Raises `KitError`.

    `number` is the number of the kit in a set; it gives the scenario of the
    kit and the tier of its documents. A kit of its own draws both from its
    seed; `tier` names the tier instead. A kit that cannot be written leaves
    nothing behind: the folder is removed. `scope` is the slice or m1
    (`specfirst.gen.scopes`; docs/decisions/ADR-048.md).
    """
    if split not in decisions.SPLITS:
        raise KitError(f"a split is one of {', '.join(decisions.SPLITS)}, not '{split}'")
    if tier is not None and tier not in documents.TIERS:
        raise KitError(f"a tier is one of {', '.join(documents.TIERS)}, not '{tier}'")
    if out.exists() and any(out.iterdir()):
        raise KitError(f"{out} is not empty")
    try:
        scopes.check(scope)
    except scopes.ScopeError as error:
        raise KitError(str(error)) from None
    make = _generate_m1 if scope == scopes.M1 else _generate
    try:
        return make(root, seed, out, split, with_r, say, number,
                    tier or documents.tier_of(seed, number))
    except Exception:
        shutil.rmtree(out, ignore_errors=True)
        raise


def _generate(root: Path, seed: str, out: Path, split: str, with_r: bool, say: Out,
              number: int | None, tier: str) -> dict:
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    try:  # a kit names frozen versions only (ADR-020, decision 1)
        versions.require_usable(root, [catalog.label, house.label], "a generated kit")
    except versions.VersionError as error:
        raise KitError(str(error)) from None
    label = study.catalog_label(catalog)
    scenario_number = scenario_of(seed, number)
    scenario = decisions.SCENARIOS[scenario_number]
    design, designs_drawn = sample_design(seed, label, split, scenario)
    # Stage S1: the decision vector, from the design alone. Then the data, made for it.
    values = draw_values(catalog, house, design, seed, split, scenario["values"])
    generated = study.generate(root, design, seed, out, values=values)
    gold.copy_house(house, out)
    log = study.read_probes(out)
    properties, defects, unfit = _attempt(
        root, catalog, house, out, design, values, log, with_r, tier,
        Stream(seed, "documents", designs.study_id(design), 0), split)
    if defects:
        raise KitError(f"study {designs.study_id(design)}: {len(defects)} defects: "
                       + "; ".join(defects[:6]))
    if unfit:
        named = sorted({line.split(":")[0] for line in unfit})
        raise KitError(f"study {designs.study_id(design)}: the twin does not separate "
                       f"{len(unfit)} pairs of alternatives that the output reads and that "
                       "no other decision makes equal: " + "; ".join(unfit[:6])
                       + f" (decisions: {', '.join(named)})")
    shutil.rmtree(out / "work", ignore_errors=True)
    import pyarrow

    written = properties.pop("documents")

    manifest = {
        "kit": FORMAT,
        "id": designs.study_id(design).lower(),
        "title": design["study"]["label"],
        "tier": "A",
        "archetype": design["archetype"],
        "slice": SLICE,
        "split": split,
        "generator": GENERATOR,
        "catalog": {"name": catalog.name, "version": catalog.version},
        "house": house.label,
        "seed_sha256": seed_sha256(seed),
        "pins": {
            "engines": {runner.ENGINE: runner.engine_version(), "pyarrow": pyarrow.__version__,
                        "R": properties["visible"]["R"]},
            "registry_sha256": sha256_file(registries.json_path(root)),
        },
        "study": {"id": designs.study_id(design), "arms": len(designs.arms(design)),
                  "designs_drawn_before": designs_drawn, "domains": generated["domains"],
                  "visible_share": generated["visible_share"]},
        # The stated design (ADR-030, decision 5), from catalog@4 on.
        **_design_record(design, catalog, out),
        "units": list(decisions.SLICE_UNITS),
        "datasets": list(gold.SLICE_DATASETS),
        "outputs": [{"unit": decisions.OUTPUT_UNIT,
                     "id": "Out_AESUM"}],
        "decisions": {"file": gold.DECISIONS,
                      "scenario": scenario_number + 1, "given": scenario["values"]},
        "documents": written,
        "probes": probe_lists(log),
        "properties": properties,
    }
    records = read_decisions(out)
    # What a person states before the analysis, from gold by a fixed rule (issue #51).
    person.write(out, design, manifest["outputs"], records)
    (out / documents.SUMMARY).write_text(
        documents.summary(manifest, design, records, manifest["probes"]["visible"],
                          manifest["probes"]["twin"]), encoding="ascii", newline="\n")
    manifest["files"] = all_files(out)
    write_manifest(out, manifest)
    return manifest


# ---- a kit of the scope m1 (ADR-048) ------------------------------------------------------


# The reasons a kit of m1 passes over a design for its data (kit.yaml, `designs_redrawn`):
# a table of its own vector over a bound (`fisher_walk`), or a decision of the
# demographics table whose every other value is (`fisher_variants`).
FISHER_WALK = "fisher_walk"
FISHER_WALK_VARIANT = "fisher_walk_variant"


def fisher_refusal(counts: list[list[int]]) -> str | None:
    """Why an exact Fisher test of a table of counts cannot be summed where a kit needs
    it, or None: the hand calculation of P2 refuses a walk of `exact.walk_size` above
    `exact.MAX_TABLES` (ADR-048, decision 5), and the engines refuse more than
    `FISHER_MAX_TABLES` tables with the table's margins (test.fisher.exact, statement 6;
    the machine's own walk, which R's counts alike). Each bound is held with the count
    and the constant of the step that refuses; a table at a bound is kept."""
    size = exact.walk_size(counts)
    if size > exact.MAX_TABLES:
        return (f"the hand calculation's walk has a size of {size} partial tables, more "
                f"than {exact.MAX_TABLES}")
    try:
        machine_methods.fisher_exact_p(counts)
    except machine_methods.MethodError as error:
        return f"the engines: {error}"
    return None


def _in_memory(catalog: catalogs.Catalog, design: dict, seed: str, vector: scopes.Vector,
               which: str, memo: dict | None) -> reference.Tables:
    """The SDTM of one dataset of a design, simulated in memory as `study.generate`
    simulates it; once per dataset of a design when `memo` is given (`m1_design`)."""
    if memo is not None and which in memo:
        return memo[which]
    people, _ = study.simulate(design, catalog, seed, which, study.VISIBLE_SHARE,
                               scopes.view(vector, scopes.SLICE_OUTPUT), vector)
    tables = sdtm.build(design, people)
    if memo is not None:
        memo[which] = tables
    return tables


def fisher_walk(catalog: catalogs.Catalog, design: dict, seed: str,
                vector: scopes.Vector, memo: dict | None = None) -> str | None:
    """Why the demographics table of a kit of m1 cannot be built or checked on the data
    of its design, or None: a table it compares with Fisher's exact test (the tests of
    anova_fisher) that one of the two bounds refuses (`fisher_refusal`), on the visible
    data or the twin, simulated in memory as `study.generate` simulates them, before any
    file is written (ADR-048, decision 5 and its amendment of gen-2c)."""
    family = "tfl-demographics"
    view = scopes.view(vector, family)
    if not scopes.included(vector, family) or \
            (view.get("tfl.tests.include") or {}).get("rule") != "anova_fisher":
        return None
    arms = reference.arms_from(gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT)))
    for which in study.PLACES:
        tables = _in_memory(catalog, design, seed, vector, which, memo)
        try:
            found = reference_demog.fisher_tables(tables, view, arms,
                                                  probes.catalog_number(design))
        except reference.CannotCalculate:
            return None  # P2 reports it as a defect of the kit
        for label, counts in found:
            why = fisher_refusal(counts)
            if why is not None:
                return f"{which}: {label}: {why}"
    return None


def fisher_variants(catalog: catalogs.Catalog, design: dict, seed: str,
                    vector: scopes.Vector, memo: dict | None = None) -> str | None:
    """Why P4 could compute no other value of a decision the demographics table of a kit
    of m1 claims, or None: every value P4 builds of it other than the kit's own
    (`verify.options`, with `decisions.fit_slots`) gives a table that a bound of Fisher's
    exact test refuses (`fisher_refusal`). Then no computed variant can separate the
    decision, and the kit would be unfit (ADR-048, decision 7 as amended of gen-2c, rule
    (2)). A decision with one refused value and another computed is left to rule (2)
    (base, 2026-12-12). A value is refused as the kit's own vector is (`fisher_walk`): a
    table refused on the visible data or the twin, simulated in memory (once per dataset
    of a design, with `memo`) before any file is written, and only when the value gives
    the table Fisher's tests. The claim is
    the condition of reaches.REACHES_M1 under the parameters P4 and the log of the probes
    take (`probes.Parameters.of_kit`); a decision the table does not read gives the
    tables of the kit's own vector, which `fisher_walk` passed."""
    from specfirst.gen import reaches

    family = "tfl-demographics"
    if not scopes.included(vector, family):
        return None
    parameters = probes.Parameters.of_kit(
        design, scopes.view(vector, scopes.SLICE_OUTPUT)).as_record()
    view = scopes.view(vector, family)
    version = probes.catalog_number(design)
    seen: dict[tuple, str | None] = {}

    def refused(changed: scopes.Vector) -> str | None:
        values = scopes.view(changed, family)
        if values["tfl.output.include"]["rule"] == "not_included" or \
                values["tfl.tests.include"]["rule"] != "anova_fisher":
            return None  # no table of Fisher's test: computed
        arms = reference.arms_from(
            gold.arms_of(design, scopes.view(changed, scopes.SLICE_OUTPUT)))
        for which in study.PLACES:
            tables = _in_memory(catalog, design, seed, vector, which, memo)
            try:
                found = reference_demog.fisher_tables(tables, values, arms, version)
            except reference.CannotCalculate:
                return None  # P4 builds it; any defect is its own
            for label, counts in found:
                key = tuple(tuple(row) for row in counts)
                if key not in seen:
                    seen[key] = fisher_refusal(counts)
                if seen[key] is not None:
                    return f"{which}: {label}: {seen[key]}"
        return None

    for entry_id, unit in list(vector):
        if (scopes.is_family(unit) and unit != family) or \
                not reaches.claimed(family, entry_id, view, parameters, version):
            continue
        choices = verify.options(catalog.entries[entry_id], design, parameters, view)
        reasons = []
        for choice in choices[1:]:
            changed = {item: dict(value) for item, value in vector.items()}
            changed[(entry_id, unit)] = dict(choice)
            decisions.fit_slots(design, changed)
            why = refused(changed)
            if why is None:
                break
            reasons.append(f"{verify.label(choice, choices)}: {why}")
        else:
            if reasons:
                return f"{entry_id}@{unit}: every other value is refused: " + \
                    "; ".join(reasons)
    return None


def m1_design(catalog: catalogs.Catalog, house: houses.House, seed: str, label: str,
              split: str, scenario: dict
              ) -> tuple[dict, int, scopes.Vector, list[tuple[int, str, str]]]:
    """The design of a kit of m1, how many designs were drawn before it, its vector, and
    the designs passed over for their data, each with its reason and why (`fisher_walk`:
    a table of the kit's own vector over a bound; `fisher_variants`: a decision of the
    demographics table whose every other value is). Such a design is drawn again as one
    that cannot carry the scenario is (`sample_design`: the seeds `<seed>/design-<n>`,
    `MAX_DESIGNS` at most), so the kit stays a function of its seed. Raises KitError,
    before any file is written, when the draws run out."""
    start, redrawn = 0, []
    while True:
        try:
            design, drawn = sample_design(seed, label, split, scenario, scopes.M1, start)
        except KitError:
            if not redrawn:
                raise
            counts = ", ".join(
                f"{reason}: {sum(1 for _, each, _ in redrawn if each == reason)}"
                for reason in (FISHER_WALK, FISHER_WALK_VARIANT)
                if any(each == reason for _, each, _ in redrawn))
            raise KitError(
                f"no design for the scenario after {MAX_DESIGNS} draws: {len(redrawn)} "
                f"passed over for their data ({counts}), the last: design "
                f"{redrawn[-1][0]} ({redrawn[-1][1]}), {redrawn[-1][2]}") from None
        vector = draw_vector(catalog, house, design, seed, split, scenario["values"])
        memo: dict = {}
        reason, why = FISHER_WALK, fisher_walk(catalog, design, seed, vector, memo)
        if why is None:
            reason, why = FISHER_WALK_VARIANT, fisher_variants(catalog, design, seed, vector,
                                                               memo)
        if why is None:
            return design, drawn, vector, redrawn
        redrawn.append((drawn, reason, why))
        start = drawn + 1


def draw_vector(catalog: catalogs.Catalog, house: houses.House, design: dict, seed: str,
                split: str, given: dict[tuple[str, str], str]) -> scopes.Vector:
    """Stage S1 of a kit of the scope m1: its vector by (entry, unit), drawn from its
    design and seed before any data exist; `given` fixes the decisions of its scenario."""
    return decisions.sample_vector(catalog, house, design,
                                   probes.Parameters.of(design).as_record(),
                                   Stream(seed, "decisions", designs.study_id(design), 0),
                                   split, given=given)


def output_ids(compiled) -> dict[str, str]:
    """family -> output ID, for every output a compile plans."""
    return {unit: display.output_id(layout) for unit, layout in sorted(compiled.layouts.items())}


def p2_output(tables: reference.Tables, design: dict, halves: list[str] | None = None):
    """P2 of one output of a kit of the scope m1, as `verify.mutate_outputs` calls it; the
    cells accepted at an exact half go to `halves`, when given."""
    def check(family: str, values: dict[str, dict], arms: list[dict],
              made: dict | None) -> list[str]:
        return verify.p2_output(family, tables, values, arms, made, design,
                                halves=halves) or []
    return check


def _reference_files(kit_dir: Path, which: str, tables: reference.Tables, design: dict,
                     vector: scopes.Vector, families: list[str], arms: list[dict]) -> None:
    for family in families:
        found = verify.reference_of(family, tables, scopes.view(vector, family), arms, design)
        if found is not None:
            write_json(kit_dir / gold.PLACES[which][1] / REFERENCE / f"{family}.json",
                       reference.as_record(found))


def _attempt_m1(root: Path, catalog: catalogs.Catalog, house: houses.House, kit_dir: Path,
                design: dict, vector: scopes.Vector, log: list[dict], with_r: bool,
                tier: str, stream: Stream, split: str
                ) -> tuple[dict, list[str], list[str], dict[str, str]]:
    """`_attempt` for a kit of the scope m1: every output of the vector, built on both
    datasets, P2 per output with a reference, P3, and P4 over every output on the twin.
    Returns also family -> output ID."""
    units = scopes.units_of(catalog, scopes.M1)
    listed = scopes.records_of(vector, catalog)
    records, written = documents.write(catalog, house, design, listed, tier, units, stream,
                                       kit_dir, split=split)
    try:
        compiled = gold.compile_records(catalog, house, records, bind=True,
                                        datasets=gold.M1_DATASETS)
    except compiler.CompileError as error:
        return {}, ["cannot compile: " + "; ".join(error.problems)], [], {}
    manifest = compiled.manifest()
    binds = {(item["id"], item["unit"]): item["binds"] for item in manifest["decisions"]}
    gold.write_spec(kit_dir / gold.SPEC, compiled)
    outputs = output_ids(compiled)
    families = list(outputs)
    arms = gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT))
    properties: dict = {}
    by_output: dict = {}
    stated, defects = _stated(design, catalog, kit_dir)
    for which in gold.PLACES:
        tables = study.read_tables(kit_dir, which)
        try:
            shown, _, record = gold.build(root, catalog, kit_dir, which, compiled, records, arms,
                                          with_r=with_r)
        except gold.GoldError as error:
            return {}, [f"{which}: cannot be built: {error}"], [], outputs
        by_output[which] = gold.reach_by_output(kit_dir, shown, catalog, records)
        _reference_files(kit_dir, which, tables, design, vector, families, arms)
        cells: dict[str, dict] = {}
        for family, output in outputs.items():
            made = shown.grids.get(output)
            halves: list[str] = []
            differ = verify.p2_output(family, tables, scopes.view(vector, family), arms, made,
                                      design, halves=halves)
            defects += [f"{which}: P2 of {family}: {problem}" for problem in differ or []]
            count = sum(len(row["cells"]) for row in made["rows"]) if made else 0
            # ADR-048, amendment of gen-2c: the cells P2 accepts at an exact half, apart.
            cells[family] = {"cells": count, "reference": differ is not None,
                             "cells_equal_to_the_reference":
                                 count - len(differ) - len(halves)
                                 if differ is not None else None,
                             verify.HALF_PROOF: len(halves)}
        defects += [f"{which}: {problem}" for problem in verify.shell_problems(kit_dir, which)]
        lines, problems = verify.p3(root, kit_dir, which, records, catalog, whole=True)
        defects += [f"{which}: P3: {problem}" for problem in problems]
        engines = record.get("engines") or {}
        if with_r and not engines.get("agree"):
            defects += [f"{which}: the engines disagree: {problem}"
                        for problem in engines.get("disagreements", ["no comparison"])]
        properties[which] = {
            "subjects": record["datasets"].get("ADSL"), "events": record["datasets"].get("ADAE"),
            "vital_signs": record["datasets"].get("ADVS"), "results": record["results"],
            "outputs": cells,
            "engines_agree": bool(engines.get("agree")) if with_r else None,
            "R": record.get("r"),
            "trace": lines[-2] if len(lines) >= 2 else "",
            # The planned arms' warnings of the build (review F4 of catalog-4d1).
            **({"warnings": record["warnings"]} if record.get("warnings") else {}),
            **_consistency(design, catalog, stated, tables, which, defects),
        }
    if defects:
        return properties, defects, [], outputs
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-kit-"))
    variant_halves: list[str] = []
    try:
        matrix, problems, unfit = verify.mutate_outputs(
            root, catalog, house, kit_dir, "twin", design, records, by_output["twin"], outputs,
            log, scratch, p2_of=p2_output(study.read_tables(kit_dir, "twin"), design,
                                          variant_halves))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    properties["twin"][f"p4_{verify.HALF_PROOF}"] = len(variant_halves)
    # Base, 2026-12-11: P4 covers every decision of the kit, and every one an output reads
    # (the reach of the gold), or the kit is not written.
    read = {f"{record['id']}@{record['unit']}" for record in records
            if set(by_output["twin"].get(gold.decision_id(record, catalog), {}))
            & set(outputs.values())}
    problems += verify.p4_coverage(matrix, records, read)
    defects += [f"twin: P4: {problem}" for problem in problems]
    write_json(kit_dir / IDENTIFIABILITY, matrix)
    states = verify.identifiable(matrix)
    final = [{**record, "binds": [bind for bind in binds.get((record["id"], record["unit"]), [])
                                  if not bind.startswith("layout:")],
              **({"identifiable": states[(record["id"], record["unit"])]}
                 if (record["id"], record["unit"]) in states else {})}
             for record in records]
    gold.write_decisions(kit_dir, final)
    properties["identifiability"] = matrix["summary"]
    properties["documents"] = written
    return properties, defects, unfit, outputs


def kept_reach(kept: dict, outputs: dict[str, str], records: list[dict],
               catalog: catalogs.Catalog) -> dict[str, dict[str, list[str]]]:
    """The reach of the gold build as the check of a written kit takes it from the kept
    matrix (`verify.mutate_outputs`' `by_output`): per decision, the outputs of its
    `outputs`. Those read only through a variant (`read_through_variants`) are left out:
    the new mutation finds them again in the variants' builds."""
    by_family = {family: output for family, output in outputs.items()}
    by_output = {verify._name(item): {by_family[family]: [] for family in item["outputs"]
                                      if family in by_family}
                 for item in kept.get("decisions") or []}
    return {gold.decision_id(record, catalog): by_output.get(
        f"{record['id']}@{record['unit']}", {}) for record in records}


def twin_coverage(catalog: catalogs.Catalog, design: dict, log: list[dict], tables: dict,
                  units: tuple[str, ...]) -> tuple[list[str], list[str]]:
    """The check of the probes of gen-1b on the twin of a kit (ADR-048, decision 9): the twin
    carries every probe that the applicable decisions of the units list, and a probe of the
    log separates every pair of their alternatives (`present.coverage`). Returns the
    problems and the decisions they concern, `<entry>@<unit>` as P4 names them: a pair names
    its decision, and the family its line names where several tables read the entry; a
    probe the twin lacks names the decisions that list it (the family of a part only) when
    no pair already names one of them."""
    _, _, problems = present.coverage(catalog, design, log, tables, "twin", units=units)
    entries = probes.slice_entries(catalog, design, units)
    by_id = {entry.id: entry for entry in entries}
    named: set[str] = set()
    lacking: list[tuple[str, str]] = []
    for problem in problems:
        head = problem.split(":", 1)[0]
        if head.startswith("probe "):
            probe, _, part = head.removeprefix("probe ").partition("@")
            lacking.append((probe, part))
            continue
        entry_id, _, family = head.partition(" (")
        if family:
            named.add(f"{entry_id}@{family.removesuffix(')')}")
        elif entry_id in by_id:
            named |= {f"{entry_id}@{unit}" for unit in by_id[entry_id].units if unit in units}
    seen = {name.split("@")[0] for name in named}
    for probe, part in lacking:
        named |= {f"{entry.id}@{unit}" for entry in entries
                  if probe in entry.probes and entry.id not in seen
                  for unit in entry.units if unit in units and part in ("", unit)}
    return problems, sorted(named)


def _generate_m1(root: Path, seed: str, out: Path, split: str, with_r: bool, say: Out,
                 number: int | None, tier: str) -> dict:
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    try:  # a kit names frozen versions only (ADR-020, decision 1)
        versions.require_usable(root, [catalog.label, house.label], "a generated kit")
    except versions.VersionError as error:
        raise KitError(str(error)) from None
    label = study.catalog_label(catalog)
    scenario_number = scenario_of(seed, number)
    scenario = decisions.m1_scenario(scenario_number)
    design, designs_drawn, vector, redrawn = m1_design(catalog, house, seed, label, split,
                                                       scenario)
    generated = study.generate(root, design, seed, out, vector=vector)
    gold.copy_house(house, out)
    log = study.read_probes(out)
    properties, defects, unfit, outputs = _attempt_m1(
        root, catalog, house, out, design, vector, log, with_r, tier,
        Stream(seed, "documents", designs.study_id(design), 0), split)
    if defects:
        raise KitError(f"study {designs.study_id(design)}: {len(defects)} defects: "
                       + "; ".join(defects[:6]))
    if unfit:
        named = sorted({line.split(":")[0] for line in unfit})
        raise KitError(f"study {designs.study_id(design)}: the twin does not separate "
                       f"{len(unfit)} pairs of alternatives that an output reads and that "
                       "no other decision makes equal: " + "; ".join(unfit[:6])
                       + f" (decisions: {', '.join(named)})")
    units = scopes.units_of(catalog, scopes.M1)
    # ADR-048, decision 9: a twin without the probes the decisions list is not written, even
    # where its other data separate every pair (gen-2c's plant of a family's probes).
    missing, named = twin_coverage(catalog, design, log, study.read_tables(out, "twin"), units)
    if missing:
        raise KitError(f"study {designs.study_id(design)}: the twin lacks the probes that the "
                       f"decisions of the design list: {len(missing)} problems: "
                       + "; ".join(missing[:6]) + f" (decisions: {', '.join(named)})")
    shutil.rmtree(out / "work", ignore_errors=True)
    import pyarrow

    written = properties.pop("documents")
    manifest = {
        "kit": FORMAT,
        "id": designs.study_id(design).lower(),
        "title": design["study"]["label"],
        "tier": "A",
        "archetype": design["archetype"],
        "scope": scopes.M1,
        "split": split,
        "generator": GENERATOR_M1,
        "catalog": {"name": catalog.name, "version": catalog.version},
        "house": house.label,
        "seed_sha256": seed_sha256(seed),
        "pins": {
            "engines": {runner.ENGINE: runner.engine_version(), "pyarrow": pyarrow.__version__,
                        "R": properties["visible"]["R"]},
            "registry_sha256": sha256_file(registries.json_path(root)),
        },
        "study": {"id": designs.study_id(design), "arms": len(designs.arms(design)),
                  "designs_drawn_before": designs_drawn, "domains": generated["domains"],
                  "visible_share": generated["visible_share"],
                  # ADR-048, the amendment of gen-2c: only a kit that passed over a design
                  # for its data names it, so that every other kit keeps its bytes.
                  **({"designs_redrawn": [{"design": number, "reason": reason}
                                          for number, reason, _ in redrawn]}
                     if redrawn else {})},
        # The stated design (ADR-030, decision 5), from catalog@4 on.
        **_design_record(design, catalog, out),
        "units": list(units),
        "datasets": list(gold.M1_DATASETS),
        "outputs": [{"unit": family, "id": outputs[family]} for family in units
                    if family in outputs],
        "decisions": {"file": gold.DECISIONS, "scenario": scenario_number + 1,
                      "given": scopes.as_list(scenario["values"])},
        "documents": written,
        "probes": probe_lists(log),
        "properties": properties,
    }
    records = read_decisions(out)
    person.write(out, design, manifest["outputs"], records)
    (out / documents.SUMMARY).write_text(
        documents.summary(manifest, design, records, manifest["probes"]["visible"],
                          manifest["probes"]["twin"]), encoding="ascii", newline="\n")
    manifest["files"] = all_files(out)
    write_manifest(out, manifest)
    return manifest


def _stated(design: dict, catalog: catalogs.Catalog,
            kit_dir: Path) -> tuple[kitdesign.Design | None, list[str]]:
    """The kit's stated design as `kitdesign` reads it, from the record the manifest will
    hold (catalog@4 on; None before), and the defects of the record."""
    record = documents.design_record(design, catalog, kit_dir)
    if record is None:
        return None, []
    stated, problems = kitdesign.parse(record, set(documents.read_texts(kit_dir)),
                                       record["features"])
    return stated, [f"the record design: {problem}" for problem in problems]


def _consistency(design: dict, catalog: catalogs.Catalog, stated: kitdesign.Design | None,
                 tables: dict[str, list[dict]], which: str, defects: list[str]) -> dict:
    """What the consistency check of the stated design lists on a dataset (ADR-030,
    decision 5), by kind, the subjects counted, for the manifest; a subject planted to be
    listed (`plant_design`, decision 7) that it does not list is a defect. Nothing before
    catalog@4."""
    if stated is None:
        return {}
    findings = kitdesign.check(stated, plant_design.as_arrow(tables))
    if plant_design.applies(design, int(catalog.version)):
        defects += [f"{which}: {problem}" for problem in plant_design.unlisted(
            plant_design.planted(design, tables), findings)]
    counted: dict[str, int] = {}
    for finding in findings:
        counted[finding.kind] = counted.get(finding.kind, 0) + len(finding.subjects)
    return {"design_check": dict(sorted(counted.items()))}


def _design_record(design: dict, catalog: catalogs.Catalog, out: Path) -> dict:
    """The key `design` of a kit's manifest, or nothing before catalog@4."""
    record = documents.design_record(design, catalog, out)
    return {"design": record} if record is not None else {}


def probe_lists(log: list[dict]) -> dict[str, list[str]]:
    """The probes of the log of a kit, by dataset (section 6.5: the visible data carry a
    part of them, recorded in the kit)."""
    return {which: sorted({line["probe"] for line in log if line["data"] == which})
            for which in gold.PLACES}


def write_manifest(kit_dir: Path, manifest: dict) -> None:
    (kit_dir / MANIFEST).write_text(
        yaml.safe_dump(manifest, sort_keys=False, default_flow_style=False, width=10_000,
                       allow_unicode=False), encoding="ascii", newline="\n")


# ---- a written kit, checked again ----------------------------------------------------------


def phrasing_problems(split: str, counted: dict) -> list[str]:
    """The held-out phrasing family (ADR-049): in every paragraph of a sealed kit, in none
    of another kit. `counted` is what `documents.problems` counted again from the kit's
    natural.json (its field `families`: family -> paragraphs). Every kit, of the slice or
    of the scope m1, is held to it."""
    phrasing, drawn = decisions.HELD_OUT["phrasing"], counted.get("families") or {}
    problems = []
    if split != "sealed" and drawn.get(phrasing):
        problems.append(f"a {split} kit has {drawn[phrasing]} paragraphs of the "
                        f"phrasing family {phrasing}, which an exam holds out")
    if split == "sealed" and (not drawn.get(phrasing) or set(drawn) - {phrasing}):
        problems.append(f"a sealed kit has paragraphs of {sorted(drawn)}, not of the held-out "
                        f"phrasing family {phrasing} alone")
    return problems


def check(root: Path, kit_dir: Path, say: Out = lambda line: None,
          mutation: bool = True, engines: bool = True) -> list[str]:
    """Why a kit folder is not a kit with the properties its manifest states.

    Everything is decided again from the files of the kit: the hashes; the
    decision records and the documents that state them (every check of
    `documents.problems`); P2, by a new hand
    calculation from the SDTM rows; P3, from the graph files; the agreement
    of the two ARD files; and P4, by a new mutation on the twin, which must
    give the matrix the kit holds. A kit that was written without the R
    engine is a problem unless `engines` is False.
    """
    from specfirst import schemas
    from specfirst.machine import results
    from specfirst.machine.canonical import read_jsonl

    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    try:
        manifest = read_manifest(kit_dir)
    except (OSError, yaml.YAMLError) as error:
        return [f"no usable {MANIFEST}: {error}"]
    problems = [f"file {problem}" for problem in
                hash_differences(manifest.get("files") or {}, all_files(kit_dir))]
    m1 = manifest.get("scope") == scopes.M1
    wanted = {"kit": FORMAT, "tier": "A", "generator": GENERATOR_M1 if m1 else GENERATOR,
              "house": house.label,
              "catalog": {"name": catalog.name, "version": catalog.version}}
    if m1:
        wanted |= {"units": list(scopes.units_of(catalog, scopes.M1)),
                   "datasets": list(gold.M1_DATASETS)}
    problems += [f"{MANIFEST}: '{key}' is {manifest.get(key)!r}, this checkout has {value!r}"
                 for key, value in wanted.items() if manifest.get(key) != value]
    if manifest.get("split") not in decisions.SPLITS:
        problems.append(f"{MANIFEST}: no split")
    if problems:
        return problems
    # The catalog the design names picks the reference and the rows of REACHES
    # (`probes.catalog_number`): it is the manifest's, as `study.generate` asks of a design.
    design = designs.load(kit_dir / "gold" / "design.yaml")
    if design.get("catalog") != study.catalog_label(catalog):
        return [f"gold/design.yaml: 'catalog' is {design.get('catalog')!r}, the manifest's is "
                f"{study.catalog_label(catalog)!r}"]
    if m1:
        return _check_m1(root, kit_dir, manifest, catalog, house, say, mutation, engines)
    records = read_decisions(kit_dir)
    values = decisions.as_values(records)
    arms = gold.arms_of(design, values)
    log = study.read_probes(kit_dir)

    # The decision records, and the documents they cite.
    for record in records:
        problems += [f"decision {record.get('id')}: {problem}"
                     for problem in schemas.problems(catalog.record_schema, record,
                                                     root=root)]
    found, counted = documents.problems(catalog, house, kit_dir, manifest, records, design, log)
    problems += [f"documents, {check}: {problem}" for check, items in found.items()
                 for problem in items]
    if held_out(design, values) and manifest["split"] != "sealed":
        problems.append(f"a {manifest['split']} kit has a factor that an exam holds out")
    problems += phrasing_problems(manifest["split"], counted)
    problems += [f"person inputs: {problem}" for problem in person.problems(
        kit_dir, design, manifest.get("outputs") or [], records)]
    say(f"kit {manifest['id']} ({manifest['split']}): {len(manifest['files'])} files have the "
        f"hashes of {MANIFEST}; {len(records)} decision records fit the schema; documents "
        f"of the tier {manifest['documents']['tier']}: {counted['recovered']} of "
        f"{counted['decisions']} decisions recovered by the parser with the house standard "
        f"and the oracle, {counted['paragraphs']} natural paragraphs pass the slot and "
        f"read-back checks, {counted['citations']} citations stand at their anchors, "
        f"{counted['visible probes']} visible probes found")

    reached = {}
    for which, (_, place) in gold.PLACES.items():
        tables = study.read_tables(kit_dir, which)
        made = verify.grid_of(kit_dir, which)
        differ = verify.p2(tables, values, arms, made, probes.catalog_number(design))
        problems += [f"{which}: P2: {problem}" for problem in differ]
        path = kit_dir / place / REFERENCE / f"{decisions.OUTPUT_UNIT}.json"
        with open(path, encoding="ascii") as handle:
            kept = json.load(handle)
        again = reference.as_record(verify.reference_of(scopes.SLICE_OUTPUT, tables, values,
                                                        arms, design))
        if kept != json.loads(json.dumps(again)):
            problems.append(f"{which}: the reference file is not the hand calculation")
        problems += [f"{which}: {problem}" for problem in verify.shell_problems(kit_dir, which)]
        lines, found = verify.p3(root, kit_dir, which, records, catalog)
        problems += [f"{which}: P3: {problem}" for problem in found]
        ard = kit_dir / place / gold.ARD
        if (ard / f"{gold.EVENT}.r.jsonl").is_file():
            rows = {name: results.by_id(read_jsonl(ard / f"{gold.EVENT}{end}"))
                    for name, end in (("Python", ".jsonl"), ("R", ".r.jsonl"))}
            agreement, disagreements = results.agreement(rows["Python"], rows["R"])
            problems += [f"{which}: the engines disagree: {problem}"
                         for problem in disagreements]
        else:
            agreement = ["the kit was written without the R engine"]
            if engines:
                problems.append(f"{which}: the kit has no results of the R engine")
        cells = sum(len(row["cells"]) for row in made["rows"]) if made else 0
        traced = next((line for line in lines if line.startswith("grid ")), "")
        say(f"  {which}: P2 {cells - len(differ)} of {cells} cells equal the hand calculation; "
            f"P3 {traced}; {'; '.join(agreement)}")
        with open(kit_dir / place / gold.GRAPH / "coverage.json", encoding="ascii") as handle:
            reached[which] = json.load(handle)["decisions"]
    if mutation:
        scratch = Path(tempfile.mkdtemp(prefix="specfirst-kit-check-"))
        try:
            matrix, defects, unfit = verify.mutate(
                root, catalog, house, kit_dir, "twin", design, records, reached["twin"], log,
                study.read_tables(kit_dir, "twin"), scratch)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
        problems += [f"twin: P4: {problem}" for problem in [*defects, *unfit]]
        with open(kit_dir / IDENTIFIABILITY, encoding="ascii") as handle:
            if json.load(handle) != json.loads(json.dumps(matrix)):
                problems.append(f"{IDENTIFIABILITY} is not the matrix a new mutation gives")
        if manifest["properties"].get("identifiability") != json.loads(json.dumps(
                matrix["summary"])):
            problems.append(f"{MANIFEST}: the identifiability summary is not that of a new "
                            "mutation")
        states = verify.identifiable(matrix)
        problems += [f"decision {r['id']}: 'identifiable' is not what the matrix says"
                     for r in records if states.get((r["id"], r["unit"])) != r.get("identifiable")
                     and (r["id"], r["unit"]) in states]
        summary = matrix["summary"]
        say(f"  twin: P4 {summary['builds']} builds of {summary['decisions']} decisions: "
            f"{len(summary['separated'])} separated, {summary['applicable']} applicable, "
            f"{len(summary['applicable_and_unseparated'])} applicable and unseparated; not "
            f"read: {', '.join(summary['unseparated_not_read']) or 'none'}; read, and equal "
            f"under the other decisions on any data that keep the premise of its row of "
            f"REACHES: "
            f"{', '.join(summary['unseparated_read']) or 'none'}")
    return problems


def _grid(kit_dir: Path, which: str, output: str) -> dict | None:
    path = kit_dir / gold.PLACES[which][1] / gold.GRID / f"{output}.json"
    if not path.is_file():
        return None
    with open(path, encoding="ascii") as handle:
        return json.load(handle)


def _check_m1(root: Path, kit_dir: Path, manifest: dict, catalog: catalogs.Catalog,
              house: houses.House, say: Out, mutation: bool, engines: bool) -> list[str]:
    """`check` for a kit of the scope m1: P2 of every output with a reference, its reference
    files, P3 with no unused ADaM column, the engines, and P4 over every output again.

    Which outputs read a decision comes from the kit's matrix (its field `outputs`, a file
    under the hashes of the manifest); every separation, claim and P2 of a variant is
    decided again by a new mutation, which must give the matrix the kit holds."""
    from specfirst import schemas
    from specfirst.machine import results
    from specfirst.machine.canonical import read_jsonl

    problems: list[str] = []
    design = designs.load(kit_dir / "gold" / "design.yaml")
    records = read_decisions(kit_dir)
    vector = scopes.as_vector(records)
    arms = gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT))
    log = study.read_probes(kit_dir)
    outputs = {item["unit"]: item["id"] for item in manifest.get("outputs") or []}
    for record in records:
        problems += [f"decision {record.get('id')}@{record.get('unit')}: {problem}"
                     for problem in schemas.problems(catalog.record_schema, record,
                                                     root=root)]
    found, counted = documents.problems(catalog, house, kit_dir, manifest, records, design, log)
    problems += [f"documents, {check}: {problem}" for check, items in found.items()
                 for problem in items]
    if held_out(design, scopes.view(vector, scopes.SLICE_OUTPUT)) and \
            manifest["split"] != "sealed":
        problems.append(f"a {manifest['split']} kit has a factor that an exam holds out")
    problems += phrasing_problems(manifest["split"], counted)
    problems += [f"person inputs: {problem}" for problem in person.problems(
        kit_dir, design, manifest.get("outputs") or [], records)]
    say(f"kit {manifest['id']} ({manifest['split']}, scope {scopes.M1}): "
        f"{len(manifest['files'])} files have the hashes of {MANIFEST}; {len(records)} "
        f"decision records; {len(outputs)} outputs; documents: {counted.get('recovered')} of "
        f"{counted.get('decisions')} decisions recovered")
    for which, (_, place) in gold.PLACES.items():
        tables = study.read_tables(kit_dir, which)
        said = []
        for family, output in outputs.items():
            view = scopes.view(vector, family)
            made = _grid(kit_dir, which, output)
            halves: list[str] = []
            differ = verify.p2_output(family, tables, view, arms, made, design, halves=halves)
            if differ is None:
                said.append(f"{family} no reference")
                continue
            problems += [f"{which}: P2 of {family}: {problem}" for problem in differ]
            kept = (((manifest.get("properties") or {}).get(which) or {}).get("outputs")
                    or {}).get(family) or {}
            if kept.get(verify.HALF_PROOF, 0) != len(halves):
                problems.append(f"{which}: P2 of {family}: {len(halves)} cells at an exact half "
                                f"({verify.HALF_PROOF}), and {MANIFEST} says "
                                f"{kept.get(verify.HALF_PROOF, 0)}")
            cells = sum(len(row["cells"]) for row in made["rows"]) if made else 0
            said.append(f"{family} {cells - len(differ) - len(halves)} of {cells}"
                        + (f" ({len(halves)} at an exact half)" if halves else ""))
            path = kit_dir / place / REFERENCE / f"{family}.json"
            again = verify.reference_of(family, tables, view, arms, design)
            if not path.is_file():
                problems.append(f"{which}: no reference file of {family}")
                continue
            with open(path, encoding="ascii") as handle:
                if json.load(handle) != json.loads(json.dumps(reference.as_record(again))):
                    problems.append(f"{which}: the reference file of {family} is not the "
                                    "hand calculation")
        problems += [f"{which}: {problem}" for problem in verify.shell_problems(kit_dir, which)]
        lines, found_p3 = verify.p3(root, kit_dir, which, records, catalog, whole=True)
        problems += [f"{which}: P3: {problem}" for problem in found_p3]
        ard = kit_dir / place / gold.ARD
        if (ard / f"{gold.EVENT}.r.jsonl").is_file():
            rows = {name: results.by_id(read_jsonl(ard / f"{gold.EVENT}{end}"))
                    for name, end in (("Python", ".jsonl"), ("R", ".r.jsonl"))}
            agreement, disagreements = results.agreement(rows["Python"], rows["R"])
            problems += [f"{which}: the engines disagree: {problem}"
                         for problem in disagreements]
        else:
            agreement = ["the kit was written without the R engine"]
            if engines:
                problems.append(f"{which}: the kit has no results of the R engine")
        say(f"  {which}: P2 cells equal to the hand calculation: {'; '.join(said)}; "
            f"{lines[-1] if lines else ''}; {'; '.join(agreement)}")
    if not mutation:
        return problems
    with open(kit_dir / IDENTIFIABILITY, encoding="ascii") as handle:
        kept = json.load(handle)
    by_output = kept_reach(kept, outputs, records, catalog)
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-kit-check-"))
    variant_halves: list[str] = []
    try:
        matrix, defects, unfit = verify.mutate_outputs(
            root, catalog, house, kit_dir, "twin", design, records, by_output, outputs, log,
            scratch, p2_of=p2_output(study.read_tables(kit_dir, "twin"), design,
                                     variant_halves))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    kept_halves = ((manifest.get("properties") or {}).get("twin") or {}).get(
        f"p4_{verify.HALF_PROOF}", 0)
    if kept_halves != len(variant_halves):
        problems.append(f"twin: P4: {len(variant_halves)} cells of the variants at an exact "
                        f"half ({verify.HALF_PROOF}), and {MANIFEST} says {kept_halves}")
    # Base, 2026-12-11: the new mutation covers every decision of the kit, and every one
    # the kit's matrix says an output reads.
    read = {verify._name(item) for item in kept.get("decisions") or [] if item.get("read")}
    covered = verify.p4_coverage(matrix, records, read)
    problems += [f"twin: P4: {problem}" for problem in [*defects, *unfit, *covered]]
    if kept != json.loads(json.dumps(matrix)):
        problems.append(f"{IDENTIFIABILITY} is not the matrix a new mutation gives")
    if manifest["properties"].get("identifiability") != json.loads(json.dumps(
            matrix["summary"])):
        problems.append(f"{MANIFEST}: the identifiability summary is not that of a new "
                        "mutation")
    states = verify.identifiable(matrix)
    problems += [f"decision {r['id']}@{r['unit']}: 'identifiable' is not what the matrix says"
                 for r in records if (r["id"], r["unit"]) in states
                 and states[(r["id"], r["unit"])] != r.get("identifiable")]
    summary = matrix["summary"]
    valued = sum(1 for record in records if record.get("value") is not None)
    say(f"  twin: P4 {summary['builds']} builds of {summary['decisions']} decisions (of the "
        f"kit's {valued} with a value; {summary['read']} read by an output) over "
        f"{len(outputs)} outputs: {len(summary['separated'])} separated "
        f"({len(summary['separated_by_refusal'])} only by a refusal), "
        f"{summary['applicable']} applicable, {len(summary['applicable_and_unseparated'])} "
        f"applicable and unseparated, {summary['pairs_refused']} pairs refused, "
        f"{summary.get('pairs_not_computed', 0)} pairs not computed")
    return problems


def held_out(design: dict, values: dict[str, dict]) -> bool:
    """Whether a kit has a factor that an exam holds out (PLAN.md section 6.7)."""
    return decisions.held_out_design(design) or decisions.held_out_combination(values)


def generate_set(root: Path, seed: str, count: int, out: Path, say: Out = print,
                 first: int = 1) -> list[dict]:
    """Write the kits `first` to `first + count - 1` of the set of a seed, each checked (P1)."""
    manifests = []
    for number in range(first, first + count):
        manifest = generate_checked(root, kit_seed(seed, number), out / f"kit-{number:03d}",
                                    split_of(number), say=say, number=number)
        manifests.append(manifest)
        summary = manifest["properties"]["identifiability"]
        say(f"kit {number} of the set: {manifest['id']}, {manifest['split']}, "
            f"{len(manifest['files'])} files; {len(summary['separated'])} of "
            f"{summary['decisions']} decisions separated on the twin")
    return manifests


# ---- P1 ----------------------------------------------------------------------------------


def hash_differences(first: dict[str, str], second: dict[str, str]) -> list[str]:
    problems = [f"{name}: only in one build" for name in sorted(set(first) ^ set(second))]
    problems += [f"{name}: the hashes differ" for name in sorted(set(first) & set(second))
                 if first[name] != second[name]]
    return problems


def kit_hashes(kit_dir: Path) -> dict[str, str]:
    """SHA-256 of every file of a kit, the manifest included."""
    return {**all_files(kit_dir), MANIFEST: sha256_file(kit_dir / MANIFEST)}


def generate_apart(root: Path, seed: str, out: Path, split: str, with_r: bool = True,
                   planted: str = "", number: int | None = None,
                   hash_seed: str | None = None, zone: str | None = APART_ZONE,
                   tier: str | None = None,
                   pair: tuple[str, str] | None = None,
                   scope: str = SLICE) -> dict[str, str]:
    """`generate` in a process of its own; returns the hashes of the kit it wrote.

    The process has another seed for Python's string hashes, another time
    zone, the C locale and another working folder than this one. The seed
    of the kit goes through standard input, not through the command line.
    `planted` names a defect that the process plants in its build. `pair`
    (catalog, house) is the default pair of that process, in place of the
    checkout's: the check of ADR-024, decision 4 builds the kits of version 2
    after the default became version 3 (std-2c2).
    """
    out.parent.mkdir(parents=True, exist_ok=True)
    package = str(Path(specfirst.__file__).resolve().parents[1])
    paths = [package, os.environ.get("PYTHONPATH", "")]
    if hash_seed is None:
        hash_seed = "1" if os.environ.get("PYTHONHASHSEED") != "1" else "2"
    env = {**os.environ, "PYTHONHASHSEED": hash_seed,
           "PYTHONPATH": os.pathsep.join(path for path in paths if path)}
    if zone:   # another time zone and the C locale; None keeps those of this process
        env.update({"TZ": zone, "LC_ALL": "C"})
    job = {"root": str(root.resolve()), "seed": seed, "out": str(out.resolve()), "split": split,
           "with_r": with_r, "planted": planted, "number": number, "tier": tier,
           "pair": list(pair) if pair else None, "scope": scope}
    done = subprocess.run([sys.executable, "-B", "-m", "specfirst.gen.kits"], cwd=out.parent,
                          env=env, input=json.dumps(job), capture_output=True, text=True)
    if done.returncode != 0:
        raise KitError("a build in a process of its own failed: "
                       + (done.stderr or done.stdout).strip()[-800:])
    return kit_hashes(out)


def generate_checked(root: Path, seed: str, out: Path, split: str = "train",
                     say: Out = lambda line: None, number: int | None = None,
                     tier: str | None = None, scope: str = SLICE) -> dict:
    """Write a kit and build it again in a process of its own: the two must be the same
    bytes (P1). The kit is removed when they are not."""
    manifest = generate(root, seed, out, split, say=say, number=number, tier=tier,
                        scope=scope)
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-kit-p1-"))
    try:
        second = generate_apart(root, seed, scratch / "second", split, number=number,
                                tier=tier, scope=scope)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    problems = hash_differences(kit_hashes(out), second)
    if problems:
        shutil.rmtree(out, ignore_errors=True)
        raise KitError(f"P1: two builds of the kit differ in {len(problems)} files, for example "
                       f"{problems[0]}")
    return manifest


def _planted_clock(people: list) -> str:
    """Planted defect: a time stamp that depends on the seed of Python's string hashes."""
    number = hash("specfirst") % 86400
    return f"2001-01-01T{number // 3600:02d}:{number // 60 % 60:02d}:{number % 60:02d}"


def _plants_nothing(planter: object) -> None:
    """A recipe that plants nothing (the planted build `without:<family>`)."""
    return None


def plant_without(family: str) -> None:
    """Planted defect of gen-2c (ADR-048 decision 9): a twin without the probes of one table
    family of M1. Every recipe of the family's module, its late parts too, plants nothing.
    The names stay: `probes.chosen` wants a recipe for each probe a decision lists, so an
    emptied table stops the build at its first probe (KeyError), before any check of the
    kit can refuse it."""
    from specfirst.gen import plant_demog, plant_socpt, plant_vitals

    module = {"tfl-ae-soc-pt": plant_socpt, "tfl-demographics": plant_demog,
              "tfl-vitals-by-visit": plant_vitals}[family]
    for name in ("RECIPES", "LATE"):
        table = getattr(module, name, None)
        if table:
            setattr(module, name, {probe: _plants_nothing for probe in table})


def main() -> int:
    """The build that `generate_apart` starts: the job is JSON on standard input."""
    job = json.loads(sys.stdin.read())
    if job.get("pair"):
        versions.DEFAULT_CATALOG, versions.DEFAULT_HOUSE = job["pair"]
    if job.get("planted") == "clock":
        study.data_stamp = _planted_clock
    elif job.get("planted") == "unfollowed":
        # Probes that do not follow the decisions of the kit (gen-2a's generator).
        original_generate = study.generate

        def generate_unfollowed(*args: object, values: dict | None = None,
                                **options: object) -> dict:
            return original_generate(*args, values=unfollowed(values), **options)

        study.generate = generate_unfollowed
    elif str(job.get("planted")).startswith("without:"):
        # A twin without the probes of one table family of M1 (gen-2c, ADR-048 decision 9):
        # the generator must refuse to write the kit.
        plant_without(job["planted"].split(":", 1)[1])
    elif job.get("planted") == "folder":
        # A manifest that names the folder it was built in.
        original = yaml.safe_dump

        def dump(data: object, **options: object) -> str:
            if isinstance(data, dict) and data.get("kit") == FORMAT:
                data = {**data, "built_in": job["out"]}
            return original(data, **options)

        yaml.safe_dump = dump
    try:
        generate(Path(job["root"]), job["seed"], Path(job["out"]), job["split"],
                 with_r=job.get("with_r", True), number=job.get("number"),
                 say=lambda line: print(line, file=sys.stderr), tier=job.get("tier"),
                 scope=job.get("scope") or SLICE)
    except KitError as error:
        print(f"cannot write the kit: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
