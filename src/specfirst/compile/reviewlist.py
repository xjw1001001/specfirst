"""The review list, written from the data (ADR-030, decision 3; issue #35, item 5).

What a person still has to decide is data from `catalog@4`: a default of the
house that is `provisional`, a rule of the parent specs the house lists under
`provisional_rules`, and a decision record of a kit that nobody confirmed
(ADR-029, decisions 2 and 3). `specfirst status --review` writes them as one
list; each item names the role that decides it, the reason, its public
sources and, when it has one, its point of the review list (`SME-<n>`).

The check "review list" holds the list to docs/state/sme-review.md, the file
an SME goes through: every point the data name is a heading of that file
(`#### SME-<n> ...`) that names the same decision. An item without a point is
no failure; the check prints it, so that it gets a number. The check reads the
file and never writes it: the base session keeps it.

The items come from the newest version of each house in standard/versions.yaml
whose defaults can be provisional, and from the kits of the repository
(kits/*/kit.yaml) whose catalog has records of version 2.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import yaml

from specfirst.compile import house as houses
from specfirst.compile import records, versions
from specfirst.compile.catalog import Catalog
from specfirst.compile.house import House
from specfirst.compile.standard_form import StandardForm, StandardFormError

FILE = "docs/state/sme-review.md"
_HEADING = re.compile(r"^#### (SME-[0-9]+) (.*)$")
_POINT = re.compile(r"^SME-[0-9]+$")
Out = Callable[[str], None]


@dataclass(frozen=True)
class Item:
    """One thing a person still decides."""

    kind: str  # default | rule | record
    where: str  # the house version, or the file and line of the record
    name: str  # the entry ID, the ID of the rule, or the ID of the record
    unit: str  # the unit of the decision; empty for a rule
    text: str  # the statement, or the text of the rule
    state: str  # proposed | rejected
    decides: str  # the role; empty when the record names none
    reason: str
    sources: str
    point: str  # SME-<n>, or empty

    @property
    def label(self) -> str:
        return f"`{self.name}`" + (f" ({self.unit})" if self.unit else "")


def house_items(catalog: Catalog, house: House) -> list[Item]:
    """The provisional defaults of a house, case by case, then its provisional rules."""
    form = StandardForm(catalog)
    found = []
    for item in houses.provisional(catalog, house):
        entry = catalog.entry(item["id"])
        try:
            text = form.render(item["id"], item["unit"], item["value"])
        except StandardFormError as error:
            text = f"(cannot render: {error})"
        if item.get("when"):
            text = f"when {item['when']}: {text}"
        alternative = entry.alternative(item["value"]["rule"])
        case = houses.case_of(catalog, house, item["id"], item["unit"], item["value"]) or {}
        cited = [houses.cited(catalog, alternative.sources or entry.sources)]
        if case.get("sources"):
            cited.append(f"the choice of this house, {houses.cited(catalog, case['sources'])}")
        found.append(Item("default", house.label, item["id"], item["unit"], text, "proposed",
                          item["decides"], " ".join(item["reason"].split()),
                          "; ".join(cited), item.get("point", "")))
    for rule in house.provisional_rules:
        found.append(Item("rule", house.label, str(rule.get("id")), "",
                          " ".join(str(rule.get("text", "")).split()), "proposed",
                          str(rule.get("decides", "")),
                          " ".join(str(rule.get("reason", "")).split()), "",
                          str(rule.get("point") or "")))
    return found


def newest_houses(root: Path) -> list[tuple[Catalog, House]]:
    """The newest version of each house, with its catalog, where its defaults can be
    provisional (a draft counts: its list is what the freeze will be asked about)."""
    newest: dict[str, versions.Version] = {}
    for version in versions.load(root).values():
        if version.kind != "house":
            continue
        name = version.label.rsplit("@", 1)[0]
        if name not in newest or version.number > newest[name].number:
            newest[name] = version
    found = []
    for name in sorted(newest):
        catalog, house = houses.load_pair(root, None, newest[name].label)
        if house.defaults_schema != houses.DEFAULTS_SCHEMA:
            found.append((catalog, house))
    return found


def kit_items(root: Path) -> tuple[list[Item], list[str]]:
    """The records of the repository's kits that nobody confirmed, and what could not be
    read. Only a kit over a catalog whose records are of version 2 has any."""
    found: list[Item] = []
    problems: list[str] = []
    known = versions.load(root)
    for path in sorted((root / "kits").glob("*/kit.yaml")):
        where = path.parent.relative_to(root).as_posix()
        with open(path, encoding="ascii") as handle:
            manifest = yaml.safe_load(handle)
        manifest = manifest if isinstance(manifest, dict) else {}
        pair = manifest.get("standard")
        label = pair.get("catalog") if isinstance(pair, dict) else None
        if label is None or label not in known or known[label].record not in records.REVIEWED:
            continue
        named = (manifest.get("build") or {}).get("decisions") or []
        for relative in [named] if isinstance(named, str) else list(named):
            file = path.parent / str(relative)
            if not file.is_file():
                problems.append(f"{where}/{relative}: named by kit.yaml and missing")
                continue
            lines = file.read_text(encoding="ascii").splitlines()
            for number, line in enumerate(lines, start=1):
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                except ValueError as error:
                    problems.append(f"{where}/{relative}:{number}: not JSON: {error}")
                    continue
                state = records.review_state(record)
                if state == "confirmed":
                    continue
                review = record.get("review") if isinstance(record.get("review"), dict) else {}
                cites = "; ".join(f"{c.get('doc')}#{c.get('anchor')}"
                                  for c in record.get("citations") or [] if isinstance(c, dict))
                found.append(Item(
                    "record", f"{where}/{relative}:{number}", str(record.get("id")),
                    str(record.get("unit", "")), str(record.get("statement", "")), state,
                    str(review.get("by", "")), "", cites, str(review.get("point", ""))))
    return found, problems


def items(root: Path) -> tuple[list[Item], list[str]]:
    """Every item of the review list, and what could not be read."""
    found: list[Item] = []
    for catalog, house in newest_houses(root):
        found += house_items(catalog, house)
    from_kits, problems = kit_items(root)
    return found + from_kits, problems


def render(found: list[Item]) -> str:
    """The list as Markdown, in the order of the data."""
    titles = {"default": "Provisional defaults", "rule": "Provisional rules of the parent specs",
              "record": "Decision records nobody confirmed"}
    lines = ["# Review list", "",
             "Written by `specfirst status --review` from the data (ADR-029, ADR-030): the "
             "provisional defaults and rules of the newest house version and the decision "
             "records of the kits that nobody confirmed. Do not edit it: change the data.", "",
             f"Items: {len(found)}; " + "; ".join(
                 f"{title.lower()}: {sum(1 for item in found if item.kind == kind)}"
                 for kind, title in titles.items()) + "."]
    for kind, title in titles.items():
        group = [item for item in found if item.kind == kind]
        if not group:
            continue
        lines += ["", f"## {title}"]
        for item in group:
            lines += ["", f"### {item.point or 'no number yet'}: {item.label}", "",
                      f"- Where: {item.where}", f"- Stated: {item.text}",
                      f"- State: {item.state}",
                      f"- Decides: {item.decides.replace('-', ' ') or 'no role named'}"]
            if item.reason:
                lines.append(f"- Reason: {item.reason}")
            if item.sources:
                lines.append(f"- Sources: {item.sources}")
    return "\n".join(lines) + "\n"


def headings(root: Path) -> dict[str, str]:
    """The points of docs/state/sme-review.md: SME-<n> -> the rest of its heading."""
    path = root / FILE
    if not path.is_file():
        return {}
    found: dict[str, str] = {}
    for line in path.read_text(encoding="ascii").splitlines():
        match = _HEADING.match(line)
        if match:
            found.setdefault(match.group(1), match.group(2))
    return found


def problems(found: list[Item], points: dict[str, str]) -> tuple[list[str], list[str]]:
    """Why the items do not fit the review file, and the items that have no number yet.

    A point is written SME-<n>, is a heading of the file, and that heading names the
    decision: the entry ID, the ID of the rule or the ID of the record, in backticks.
    """
    wrong, unnumbered = [], []
    for item in found:
        said = f"{item.where}: {item.label}"
        if not item.point:
            unnumbered.append(said)
        elif not _POINT.match(item.point):
            wrong.append(f"{said}: the point '{item.point}' is not written SME-<n>")
        elif item.point not in points:
            wrong.append(f"{said}: the point {item.point} is no heading of {FILE}")
        elif f"`{item.name}`" not in points[item.point]:
            wrong.append(f"{said}: {item.point} is the heading '{points[item.point]}' of "
                         f"{FILE}, which does not name `{item.name}`")
    return wrong, unnumbered


def check(root: Path, out: Out) -> bool:
    """The gate check "review list"."""
    found, unread = items(root)
    wrong, unnumbered = problems(found, headings(root))
    out(f"review list: items from the data {len(found)} "
        f"(provisional defaults {sum(1 for item in found if item.kind == 'default')}, "
        f"provisional rules {sum(1 for item in found if item.kind == 'rule')}, "
        f"records nobody confirmed {sum(1 for item in found if item.kind == 'record')}); "
        f"with a point of {FILE}: {len(found) - len(unnumbered)}")
    for said in unnumbered:
        out(f"  no number yet: {said}")
    for problem in unread + wrong:
        out(f"  {problem}")
    out(f"review list: {len(unread) + len(wrong)} problems")
    return not (unread or wrong)


def run(root: Path, out: Out = print, target: Path | None = None) -> int:
    """`specfirst status --review`: print the list, or write it to a file, then the check."""
    found, _ = items(root)
    text = render(found)
    if target is None:
        out(text.rstrip("\n"))
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="ascii", newline="\n")
        out(f"wrote {target}")
    return 0 if check(root, out) else 1
