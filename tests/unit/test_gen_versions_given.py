"""Who tells the generator's reference the version of the catalog (review of catalog-5a, F2 and
F3).

From catalog-5a the reference of specfirst.gen depends on the catalog the design of a study
names (`probes.catalog_number`). A function of it that is called without a version takes the
default pair's. Every call without one is listed here, by the module and the function it
stands in, as docs/state/std.md lists them for part catalog-5d; a new one fails this test, and
so does one that is gone. The calls that check a kit (`verify.p2`) all name the design's
version, never None or a number.

`gen verify` also holds that name to the catalog the manifest of the kit names (F4).

Planted (rule R5): a call without the version, one with None, and one with a number; a design
that names another catalog than its manifest, and one that names no version.
"""

from __future__ import annotations

import ast
import inspect

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import (
    gold,
    kits,
    reference,
    reference_demog,
    reference_socpt,
    reference_vitals,
    scopes,
    study,
    verify,
)

MODULES = (reference, reference_demog, reference_socpt, reference_vitals)
NAMES = {module.__name__.rsplit(".", 1)[1]: module for module in (*MODULES, verify)}
# The calls without a version: (module, function it stands in) -> what it calls. The planters
# plant for the default pair, and Fisher's tables are counts; between catalog@4 and
# catalog@5 none of them gives another result.
OPEN = {
    ("kits", "fisher_variants"): {"reference_demog.fisher_tables"},
    ("kits", "fisher_walk"): {"reference_demog.fisher_tables"},
    ("plant_demog", "table"): {"reference.columns"},
    ("plant_socpt", "counts_of"): {"reference.people"},
    ("plant_vitals", "cells"): {"reference.columns", "reference_vitals.analysis_records"},
    ("plant_vitals", "mean_texts"): {"reference_vitals.table"},
    ("plant_vitals", "table_apart"): {"reference_vitals.table"},
    ("probes", "spared_column"): {"reference.people"},
}


def _versioned() -> dict[str, int | None]:
    """The functions of the reference and of its check that take a version, with its place
    among their arguments; `fisher_tables`, which reads the subjects of its columns by a
    version and takes none, has no place."""
    found: dict[str, int | None] = {"reference_demog.fisher_tables": None}
    for short, module in NAMES.items():
        for name, function in inspect.getmembers(module, inspect.isfunction):
            names = list(inspect.signature(function).parameters)
            if function.__module__ == module.__name__ and "version" in names:
                found[f"{short}.{name}"] = names.index("version")
    return found


def _calls(text: str, short: str) -> list[tuple[str, str, ast.expr | None]]:
    """(the function a call stands in, what it calls, the version it gives or None) for each
    call of a function of `_versioned` in a module of specfirst.gen."""
    versioned, found = _versioned(), []

    def walk(node: ast.AST, inside: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.Call):
                called = ast.unparse(child.func)
                called = called if "." in called else f"{short}.{called}"
                called = ".".join(called.split(".")[-2:])
                called = {"demog": "reference_demog"}.get(called.split(".")[0],
                                                          called.split(".")[0]) \
                    + "." + called.split(".")[1]
                if called in versioned:
                    place = versioned[called]
                    given = next((word.value for word in child.keywords
                                  if word.arg == "version"), None)
                    if given is None and place is not None and len(child.args) > place:
                        given = child.args[place]
                    found.append((inside, called, given))
            walk(child, child.name if isinstance(child, ast.FunctionDef) and not inside
                 else inside)

    walk(ast.parse(text), "")
    return found


def _all(root) -> dict[str, list[tuple[str, str, ast.expr | None]]]:
    return {path.stem: _calls(path.read_text(encoding="ascii"), path.stem)
            for path in sorted((root / "src" / "specfirst" / "gen").glob("*.py"))}


def _without(calls) -> dict[tuple[str, str], set[str]]:
    found: dict[tuple[str, str], set[str]] = {}
    for module, items in calls.items():
        for inside, called, given in items:
            if given is None:
                found.setdefault((module, inside), set()).add(called)
    return found


def test_every_call_without_a_version_is_listed(root):
    # `fisher_tables` itself reads the subjects of its columns without one.
    own = {("reference_demog", "fisher_tables"): {"reference_demog._subjects"}}
    assert _without(_all(root)) == {**OPEN, **own}


def test_no_other_package_calls_the_reference(root):
    """The list above is of specfirst.gen; nothing else of the package imports the
    reference."""
    for path in sorted((root / "src" / "specfirst").rglob("*.py")):
        if path.parent.name != "gen":
            assert "gen.reference" not in path.read_text(encoding="ascii"), path.name


def _wrong_versions(calls) -> list[str]:
    return sorted(f"{module}.{inside}: {ast.unparse(given) if given else 'none'}"
                  for module, items in calls.items() for inside, called, given in items
                  if called == "verify.p2" and (given is None or ast.unparse(given) not in (
                      "probes.catalog_number(design)", "version")))


def test_every_check_of_a_kit_names_the_version_of_its_design(root):
    calls = _all(root)
    places = [f"{module}.{inside}" for module, items in calls.items()
              for inside, called, _ in items if called == "verify.p2"]
    assert sorted(set(places)) == ["gate2.planted_p2", "kits._attempt", "kits.check",
                                   "verify.mutate"]
    assert _wrong_versions(calls) == []
    # `version` of gate2.planted_p2 is the design's.
    text = (root / "src" / "specfirst" / "gen" / "gate2.py").read_text(encoding="ascii")
    planted = next(node for node in ast.parse(text).body
                   if isinstance(node, ast.FunctionDef) and node.name == "planted_p2")
    given = [ast.unparse(node.value) for node in ast.walk(planted) if isinstance(node, ast.Assign)
             and ast.unparse(node.targets[0]) == "version"]
    assert given == ["probes.catalog_number(design)"]


@pytest.mark.parametrize("version", ["", ", None", ", 4"])
def test_a_planted_check_without_the_version_of_the_design_is_named(version):
    text = ("def check(kit_dir):\n"
            f"    return verify.p2(tables, values, arms, made{version})\n")
    said = _wrong_versions({"kits": _calls(text, "kits")})
    assert said == [f"kits.check: {version.removeprefix(', ') or 'none'}"]


class Reached(Exception):
    """The check went on to the decision records of the kit."""


@pytest.mark.parametrize("scope", [None, scopes.M1])
@pytest.mark.parametrize("label", ["specfirst-m1 5", "specfirst-m1 3", "specfirst-m1 four", None])
def test_gen_verify_holds_the_catalog_of_the_design_to_the_manifest(
        root, tmp_path, monkeypatch, scope, label):
    """The catalog the design names picks the reference and the rows of REACHES, so a design
    that names another catalog than the manifest is a problem of the kit (F4)."""
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    manifest = {"id": "k", "kit": kits.FORMAT, "tier": "A", "house": house.label, "split": "dev",
                "generator": kits.GENERATOR_M1 if scope else kits.GENERATOR,
                "catalog": {"name": catalog.name, "version": catalog.version}, "files": {}}
    if scope:
        manifest |= {"scope": scope, "units": list(scopes.units_of(catalog, scope)),
                     "datasets": list(gold.M1_DATASETS)}
    named = {"catalog": study.catalog_label(catalog)}

    def reached(kit_dir):
        raise Reached

    monkeypatch.setattr(kits, "read_manifest", lambda kit_dir: manifest)
    monkeypatch.setattr(kits, "all_files", lambda kit_dir: {})
    monkeypatch.setattr(kits.designs, "load", lambda path: named)
    monkeypatch.setattr(kits, "read_decisions", reached)
    with pytest.raises(Reached):        # the control: the design names the manifest's catalog
        kits.check(root, tmp_path, lambda line: None)
    named["catalog"] = label
    assert kits.check(root, tmp_path, lambda line: None) == [
        f"gold/design.yaml: 'catalog' is {label!r}, the manifest's is "
        f"{study.catalog_label(catalog)!r}"]
