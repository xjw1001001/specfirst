"""Who tells the generator's reference the version of the catalog (review of catalog-5a, F2 and
F3).

From catalog-5a the reference of specfirst.gen depends on the catalog the design of a study
names (`probes.catalog_number`). A function of it that is called without a version takes the
default pair's. Every call without one is listed here, by the module and the function it
stands in, as docs/state/std.md lists them for part catalog-5d; a new one anywhere in the
package fails this test, and so does one that is gone. The names are resolved from the imports
of each module, whatever the alias; a function reached in another way (getattr, a table of
functions of another module) is not seen. The calls that check a kit (`verify.p2`) all name
the design's version, never None or a number.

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

GEN = "specfirst.gen"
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


def _names(tree: ast.Module, module: str) -> dict[str, str]:
    """What each name of a module stands for: its imports, at any depth and under any alias,
    and its own functions; the full dotted name."""
    found = {node.name: f"{module}.{node.name}" for node in tree.body
             if isinstance(node, ast.FunctionDef)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for item in node.names:
                name = item.name if item.asname else item.name.split(".")[0]
                found[item.asname or name] = name
        elif isinstance(node, ast.ImportFrom):
            base = ".".join(module.split(".")[:-node.level]) if node.level else ""
            source = ".".join(part for part in (base, node.module) if part)
            for item in node.names:
                found[item.asname or item.name] = f"{source}.{item.name}"
    return found


def _dotted(node: ast.expr, names: dict[str, str]) -> str | None:
    """The full name of `a.b.c`, its first part resolved; None for any other expression."""
    rest = []
    while isinstance(node, ast.Attribute):
        rest.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name) or node.id not in names:
        return None
    return ".".join([names[node.id], *reversed(rest)])


def _local(node: ast.FunctionDef) -> set[str]:
    """The names a function of a module gives a meaning of its own: its arguments, and what
    is assigned in it (`table`, `columns` are names of variables too)."""
    return {part.arg for part in ast.walk(node) if isinstance(part, ast.arg)} | {
        part.id for part in ast.walk(node)
        if isinstance(part, ast.Name) and isinstance(part.ctx, ast.Store)}


NOT_CALLED = "named, not called"


def _calls(text: str, module: str) -> list[tuple[str, str, ast.expr | str | None]]:
    """(the function a use stands in, what it uses, the version) for each use of a function of
    `_versioned` in a module, by its imports: the version a call gives, None for a call
    without one, NOT_CALLED where the function is handed on without a call."""
    versioned = {f"{GEN}.{name}": place for name, place in _versioned().items()}
    tree = ast.parse(text)
    every, found = _names(tree, module), []

    def walk(node: ast.AST, inside: str, names: dict[str, str]) -> None:
        for child in ast.iter_child_nodes(node):
            func = child.func if isinstance(child, ast.Call) else None
            called = _dotted(func, names) if func is not None else None
            if called in versioned:
                place = versioned[called]
                given = next((word.value for word in child.keywords if word.arg == "version"),
                             None)
                if given is None and place is not None and len(child.args) > place:
                    given = child.args[place]
                found.append((inside, called.removeprefix(f"{GEN}."), given))
                for part in (*child.args, *(word.value for word in child.keywords)):
                    walk(ast.Expression(part), inside, names)
                continue
            if isinstance(child, ast.Attribute | ast.Name) and isinstance(child.ctx, ast.Load):
                named = _dotted(child, names)
                if named in versioned:
                    found.append((inside, named.removeprefix(f"{GEN}."), NOT_CALLED))
                    continue
            if isinstance(child, ast.FunctionDef) and not inside:
                hidden = _local(child)
                walk(child, child.name,
                     {name: full for name, full in every.items() if name not in hidden})
            else:
                walk(child, inside, names)

    walk(tree, "", every)
    return found


def _all(root) -> dict[str, list[tuple[str, str, ast.expr | str | None]]]:
    """The uses in every module of the package, by its name: short in specfirst.gen."""
    found = {}
    for path in sorted((root / "src" / "specfirst").rglob("*.py")):
        module = ".".join(path.relative_to(root / "src").with_suffix("").parts)
        found[module.removeprefix(f"{GEN}.")] = _calls(path.read_text(encoding="ascii"), module)
    return found


def _without(calls, given: str | None = None) -> dict[tuple[str, str], set[str]]:
    """The uses whose version is `given`: None, a call without one."""
    found: dict[tuple[str, str], set[str]] = {}
    for module, items in calls.items():
        for inside, called, said in items:
            if said is given:
                found.setdefault((module, inside), set()).add(called)
    return found


@pytest.fixture(scope="module")
def uses(root):
    return _all(root)


def test_every_call_without_a_version_is_listed(uses):
    # `fisher_tables` itself reads the subjects of its columns without one.
    own = {("reference_demog", "fisher_tables"): {"reference_demog._subjects"}}
    assert _without(uses) == {**OPEN, **own}


def test_only_the_generator_calls_the_reference(uses):
    """And one function hands the four tables on, which it then calls with the version of the
    design (`verify.reference_of`)."""
    assert {module for module, items in uses.items() if items} == {
        "gate2", "kits", "plant_demog", "plant_socpt", "plant_vitals", "present", "probes",
        "reference", "reference_demog", "reference_socpt", "reference_vitals", "verify"}
    assert _without(uses, NOT_CALLED) == {("verify", "reference_of"): {
        "reference.table", "reference_demog.table", "reference_socpt.table",
        "reference_vitals.table"}}


@pytest.mark.parametrize("text", [
    "from specfirst.gen import reference\ndef f():\n    reference.people(1, 2)\n",
    "from specfirst.gen import reference as hand\ndef f():\n    hand.people(1, 2)\n",
    "from specfirst.gen.reference import people\ndef f():\n    people(1, 2)\n",
    "from specfirst.gen.reference import people as who\ndef f():\n    who(1, 2)\n",
    "import specfirst.gen.reference\ndef f():\n    specfirst.gen.reference.people(1, 2)\n",
    "import specfirst.gen.reference as hand\ndef f():\n    hand.people(1, 2)\n",
    "def f():\n    from ..gen import reference\n    return [reference.people(1, 2)]\n",
    "from specfirst.gen import reference\ndef f():\n    len(reference.people(1, 2))\n",
])
def test_a_planted_call_in_another_package_is_seen(text):
    """The forms of an import (the addendum of the review, New 1)."""
    assert _calls(text, "specfirst.score.kit") == [("f", "reference.people", None)]


def test_a_planted_function_handed_on_is_seen():
    text = ("from specfirst.gen import reference\n"
            "def f(rows):\n    return map(reference.people, rows)\n")
    assert _calls(text, "specfirst.score.kit") == [("f", "reference.people", NOT_CALLED)]


def test_a_variable_of_the_name_of_a_function_is_not_the_function():
    text = ("def people(tables, values, version=None):\n    return []\n"
            "def f(rows):\n    people = rows\n    return len(people)\n"
            "def g(people):\n    return people\n"
            "def h(rows):\n    return people(rows, {})\n")
    assert _calls(text, "specfirst.gen.reference") == [("h", "reference.people", None)]


def _wrong_versions(calls) -> list[str]:
    return sorted(f"{module}.{inside}: {ast.unparse(given) if given else 'none'}"
                  for module, items in calls.items() for inside, called, given in items
                  if called == "verify.p2" and (given is None or ast.unparse(given) not in (
                      "probes.catalog_number(design)", "version")))


def test_every_check_of_a_kit_names_the_version_of_its_design(root, uses):
    places = [f"{module}.{inside}" for module, items in uses.items()
              for inside, called, _ in items if called == "verify.p2"]
    assert sorted(set(places)) == ["gate2.planted_p2", "kits._attempt", "kits.check",
                                   "verify.mutate"]
    assert _wrong_versions(uses) == []
    # `version` of gate2.planted_p2 is the design's.
    text = (root / "src" / "specfirst" / "gen" / "gate2.py").read_text(encoding="ascii")
    planted = next(node for node in ast.parse(text).body
                   if isinstance(node, ast.FunctionDef) and node.name == "planted_p2")
    given = [ast.unparse(node.value) for node in ast.walk(planted) if isinstance(node, ast.Assign)
             and ast.unparse(node.targets[0]) == "version"]
    assert given == ["probes.catalog_number(design)"]


@pytest.mark.parametrize("version", ["", ", None", ", 4"])
def test_a_planted_check_without_the_version_of_the_design_is_named(version):
    text = ("from specfirst.gen import verify\n"
            "def check(kit_dir):\n"
            f"    return verify.p2(tables, values, arms, made{version})\n")
    said = _wrong_versions({"kits": _calls(text, "specfirst.gen.kits")})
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
