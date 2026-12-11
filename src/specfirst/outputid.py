"""Output identity (issue #38, docs/decisions/ADR-033.md): which output an output is.

A table family (a unit of kind `table_family` of the catalog, or `custom:<slug>`
for a family the catalog does not hold yet, PLAN.md section 10) gives one output,
or several that differ by a variant key. The key has one value on each axis it
names; an axis it does not name is the family's own (all events, the planned
analysis set, the whole study, the one analysis, one layout):

    subset       the records counted: serious events, related events, ...
    population   the analysis set, where a family is printed for several
    period       the part of the study a table covers: a treatment period, or
                 the time point of an analysis (week 8, 16, 24)
    cut          the data cut: an interim, the primary or the final analysis
    component    one of the layouts a delivered table is printed in (the
                 horizontal and the vertical vital signs of CDISC's ARS example
                 "Common Safety Displays", Out14-3-3-1a and -1b)

The axes and their order are taken per recommendation and wait for the review
of a subject matter expert (SME-54 of docs/state/sme-review.md).

An output is its family plus its variant key: its variant ID, written
`tfl-ae-soc-pt[subset=serious][cut=final]`, the axes in the order above (`parse`
reads one back; an ID with its axes in another order is refused, so that one
output has one ID). Each is
an output of its own in the reporting event (ARS v1: an `Output` in
`mainListOfContents`), with its own layout. Two outputs are the same output when
they have the same variant ID, never because they are of one family: pairing by
family pairs the serious events with all events, or drops one of the two.

The components of a delivered table travel together. The outputs of one family
that differ on the axis `component` alone are one table printed in parts: a task
cut from a kit takes all of them or none (`cut_problems`).

The planning score (`plan`): the outputs a candidate planned against the outputs
of gold, by variant ID, as precision and recall. A missing and an extra output
are listed by the axes on which they differ from the nearest output of the same
family on the other side; `family` when the other side has none of the family.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

AXES = ("subset", "population", "period", "cut", "component")
COMPONENT = "component"
FAMILY_AXIS = "family"  # the axis of an output whose family the other side does not have

_FAMILY = re.compile(r"^(custom:)?[a-z][a-z0-9-]*$")
_VALUE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


class IdentityError(ValueError):
    """A family or a variant key that is not one."""


@dataclass(frozen=True, order=True)
class Variant:
    """One output: its family and its variant key, the axes in the order of `AXES`."""

    family: str
    key: tuple[tuple[str, str], ...] = ()

    @property
    def id(self) -> str:
        """The variant ID: the family, then `[axis=value]` for every axis of the key."""
        return self.family + "".join(f"[{axis}={value}]" for axis, value in self.key)

    def on(self, axis: str) -> str | None:
        """The value on an axis; None: the family's own."""
        return dict(self.key).get(axis)

    def without(self, axis: str) -> Variant:
        return Variant(self.family, tuple(item for item in self.key if item[0] != axis))


def variant(family: object, key: object = None) -> Variant:
    """The output of a family with a variant key (a mapping of axis to value, or None).
    Raises `IdentityError` with every problem."""
    problems = []
    if not isinstance(family, str) or not _FAMILY.fullmatch(family):
        problems.append(f"family {family!r}: must match {_FAMILY.pattern}")
    if key is None:
        key = {}
    if not isinstance(key, Mapping):
        problems.append("variant: must map an axis to its value")
        key = {}
    for axis, value in key.items():
        if axis not in AXES:
            problems.append(f"variant: unknown axis {axis!r} (the axes are {', '.join(AXES)})")
        elif not isinstance(value, str) or not _VALUE.fullmatch(value):
            problems.append(f"variant, axis {axis}: the value {value!r} must match "
                            f"{_VALUE.pattern}")
    if problems:
        raise IdentityError("; ".join(problems))
    return Variant(str(family), tuple((axis, key[axis]) for axis in AXES if axis in key))


_ID = re.compile(r"^(?P<family>[^\[\]]+)(?P<key>(\[[^\[\]=]+=[^\[\]=]+\])*)$")
_AXIS = re.compile(r"\[([^\[\]=]+)=([^\[\]=]+)\]")


def parse(text: object) -> Variant:
    """The output a variant ID names: `family[axis=value]...`, the axes in the order of
    `AXES`, each at most once. Raises `IdentityError`; `parse(one.id) == one`."""
    found = _ID.fullmatch(text) if isinstance(text, str) else None
    if found is None:
        raise IdentityError(f"{text!r} is no variant ID: family[axis=value]..., the axes "
                            f"{', '.join(AXES)} in this order")
    pairs = _AXIS.findall(found["key"])
    names = [axis for axis, _ in pairs]
    one = variant(found["family"], dict(pairs))
    if len(set(names)) < len(names) or one.id != text:
        raise IdentityError(f"{text!r}: each axis stands once, in the order "
                            f"{', '.join(AXES)} (this output is {one.id})")
    return one


def identity_problems(outputs: Mapping[str, Variant]) -> list[str]:
    """Why the outputs of one kit (output ID -> its variant) are not told apart: two
    with one variant ID; or, of one table, an output with a component beside one
    without (the table is whole or printed in parts, not both)."""
    problems = []
    by_variant: dict[Variant, list[str]] = {}
    for name, one in sorted(outputs.items()):
        by_variant.setdefault(one, []).append(name)
    for one, names in sorted(by_variant.items()):
        if len(names) > 1:
            problems.append(f"the outputs {', '.join(names)} have one variant ID, {one.id}")
    for table, names in sorted(tables(outputs).items()):
        whole = [name for name in names if outputs[name].on(COMPONENT) is None]
        if whole and len(names) > len(whole):
            problems.append(f"{table.id}: {', '.join(whole)} is the whole table, and "
                            f"{', '.join(sorted(set(names) - set(whole)))} a component of it")
    return problems


def tables(outputs: Mapping[str, Variant]) -> dict[Variant, list[str]]:
    """The delivered tables of a kit: the output IDs that differ on the axis `component`
    alone, by what they share (the variant without its component)."""
    found: dict[Variant, list[str]] = {}
    for name, one in sorted(outputs.items()):
        found.setdefault(one.without(COMPONENT), []).append(name)
    return found


def cut_problems(outputs: Mapping[str, Variant], taken: Iterable[str]) -> list[str]:
    """Why a cut may not take these outputs of a kit: an output the kit does not have, an
    output named twice, or a table of which the cut takes some components and not all."""
    wanted = list(taken)
    problems = [f"the kit has no output {name}" for name in sorted(set(wanted) - set(outputs))]
    problems += [f"the output {name} is taken twice" for name in sorted(set(wanted))
                 if wanted.count(name) > 1]
    for table, names in sorted(tables(outputs).items()):
        left = [name for name in names if name not in wanted]
        if left and len(left) < len(names):
            took = [name for name in names if name in wanted]
            problems.append(
                f"{table.id} is one table in {len(names)} components: the cut takes "
                f"{', '.join(took)} and leaves {', '.join(left)}; take every component or none")
    return problems


# ---- the planning score -------------------------------------------------------------------


def _differing(one: Variant, other: Variant) -> tuple[str, ...]:
    return tuple(axis for axis in AXES if one.on(axis) != other.on(axis))


def axes_of(one: Variant, others: Iterable[Variant]) -> tuple[str, ...]:
    """The axes on which an output differs from the nearest outputs of its family among
    `others` (those that differ on the fewest axes; when several are as near, the axes of
    all of them: an output made by crossing two axes is listed on both). `family` when
    `others` has none of the family."""
    kin = [other for other in others if other.family == one.family and other != one]
    if not kin:
        return (FAMILY_AXIS,)
    differing = [_differing(one, other) for other in kin]
    nearest = min(len(axes) for axes in differing)
    named = {axis for axes in differing if len(axes) == nearest for axis in axes}
    return tuple(axis for axis in AXES if axis in named)


@dataclass(frozen=True)
class Planning:
    """The outputs a candidate planned against the outputs of gold, by variant ID."""

    gold: tuple[Variant, ...]
    planned: tuple[Variant, ...]

    @property
    def matched(self) -> tuple[Variant, ...]:
        return tuple(one for one in self.gold if one in set(self.planned))

    @property
    def missing(self) -> tuple[Variant, ...]:
        """Outputs of gold that the candidate did not plan."""
        return tuple(one for one in self.gold if one not in set(self.planned))

    @property
    def extra(self) -> tuple[Variant, ...]:
        """Outputs the candidate planned and gold does not have."""
        return tuple(one for one in self.planned if one not in set(self.gold))

    @property
    def perfect(self) -> bool:
        return not self.missing and not self.extra

    def missing_by_axis(self) -> dict[str, list[str]]:
        return _by_axis(self.missing, self.planned)

    def extra_by_axis(self) -> dict[str, list[str]]:
        return _by_axis(self.extra, self.gold)

    def lines(self) -> list[str]:
        """Recall and precision, each with its denominator; then what is missing and what
        is extra, by axis."""
        hit = len(self.matched)
        said = [f"planned outputs: recall {hit} of {len(self.gold)} outputs in gold; precision "
                + (f"{hit} of {len(self.planned)} outputs planned" if self.planned
                   else "none to judge (no output planned)")]
        for word, found in (("missing", self.missing_by_axis()), ("extra", self.extra_by_axis())):
            if found:
                said.append(f"planned outputs, {word}: " + "; ".join(
                    f"on the axis {axis}: {', '.join(names)}" for axis, names in found.items()))
        return said


def _by_axis(found: tuple[Variant, ...], others: tuple[Variant, ...]) -> dict[str, list[str]]:
    listed: dict[str, list[str]] = {}
    for one in found:
        for axis in axes_of(one, others):
            listed.setdefault(axis, []).append(one.id)
    order = (*AXES, FAMILY_AXIS)
    return {axis: sorted(listed[axis]) for axis in order if axis in listed}


def plan(gold: Iterable[Variant], planned: Iterable[Variant]) -> Planning:
    """The planning score of a candidate. Each side names an output once: an output named
    twice is a problem of the kit or of the build (`identity_problems`), not a plan."""
    ours, theirs = tuple(sorted(set(gold))), tuple(sorted(set(planned)))
    return Planning(ours, theirs)
