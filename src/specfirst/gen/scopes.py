"""The scope of a generated kit, and its decision vector by (entry, unit) (ADR-048).

A scope is the list of units whose decisions a kit makes and whose outputs it
builds:

    ae-summary-first    the slice of ADR-005: three modules and the adverse event
                        summary. The kits of the seed gen-2a, which the gates of the
                        slice and of the read track generate, have this scope; their
                        vector is entry -> value (`specfirst.gen.decisions.sample`).
    m1                  every unit of the catalog: the modules and the four table
                        families of M1 (catalog@3: demographics, adverse event
                        summary, adverse events by organ class and term, vital signs
                        by visit). Its vector is (entry, unit) -> value.

A decision is keyed by its entry and its unit, as its record is. An entry of
every family (`tfl.population` and the others with `units` in the catalog) has
one value per family. Code that reads one table reads a view of the vector
(`view`): entry -> value, with the family's own value of such an entry and the
value of every module. The view of `tfl-ae-summary` of an m1 vector has the
form of a slice vector, so the recipes, the conditions and the hand
calculation of the adverse event summary read it as they read the slice.
"""

from __future__ import annotations

from specfirst.compile import catalog as catalogs
from specfirst.compile import predicate
from specfirst.gen import design as designs

SLICE = "ae-summary-first"
M1 = "m1"
SCOPES = (SLICE, M1)
# The units of the slice "adverse event summary first" (docs/decisions/ADR-005.md).
SLICE_UNITS = ("mod-treatment", "mod-populations", "mod-ae-emergence", "tfl-ae-summary")
SLICE_OUTPUT = "tfl-ae-summary"

Key = tuple[str, str]
Vector = dict[Key, dict]
Values = dict[str, dict]


class ScopeError(ValueError):
    """Not a scope, or a vector that does not fit one."""


def check(scope: str) -> str:
    if scope not in SCOPES:
        raise ScopeError(f"a scope is one of {', '.join(SCOPES)}, not '{scope}'")
    return scope


def units_of(catalog: catalogs.Catalog, scope: str) -> tuple[str, ...]:
    """The units of a scope, in the order of the catalog."""
    if check(scope) == SLICE:
        return SLICE_UNITS
    return tuple(catalog.units)


def is_family(unit: str) -> bool:
    """Whether a unit is a table family (its ID starts with tfl-, as in every catalog)."""
    return unit.startswith("tfl-")


def families(units: tuple[str, ...]) -> tuple[str, ...]:
    """The table families among units, in their order."""
    return tuple(unit for unit in units if is_family(unit))


def keys(catalog: catalogs.Catalog, design: dict, units: tuple[str, ...]) -> list[Key]:
    """The (entry, unit) pairs a study of this design decides for these units, in the
    order of the catalog: the entry applies to the design and the unit is one of them."""
    features = designs.features(design)
    wanted = set(units)
    return [(entry_id, unit) for entry_id, unit in catalog.keys() if unit in wanted
            and predicate.evaluate(predicate.parse(catalog.entry(entry_id).applies_when),
                                   features)]


def view(vector: Vector, family: str) -> Values:
    """entry -> value as one table reads the vector: its own value of an entry of every
    family, and the value of every module. Entries of other families are not in it."""
    return {entry_id: value for (entry_id, unit), value in vector.items()
            if unit == family or not is_family(unit)}


def as_vector(records: list[dict]) -> Vector:
    """Decision records as (entry, unit) -> value; a record without a value is left out."""
    return {(record["id"], record["unit"]): record["value"] for record in records
            if record.get("value") is not None}


def records_of(vector: Vector, catalog: catalogs.Catalog) -> list[dict]:
    """A vector as (id, unit, value) records in the order of the catalog."""
    order = {key: n for n, key in enumerate(catalog.keys())}
    return [{"id": entry_id, "unit": unit, "value": vector[(entry_id, unit)]}
            for entry_id, unit in sorted(vector, key=lambda key: order[key])]


def included(vector: Vector, family: str) -> bool:
    """Whether a family's output is planned (`tfl.output.include`); a family the vector
    does not decide is not."""
    value = vector.get(("tfl.output.include", family))
    return value is not None and value.get("rule") == "included"


def outputs(vector: Vector, units: tuple[str, ...]) -> tuple[str, ...]:
    """The families of the units whose output the vector includes."""
    return tuple(family for family in families(units) if included(vector, family))


def as_list(given: dict[Key, str]) -> list[dict]:
    """The decisions a scenario gives, for a manifest: id, unit, rule, sorted."""
    return [{"id": entry_id, "unit": unit, "rule": rule}
            for (entry_id, unit), rule in sorted(given.items())]
