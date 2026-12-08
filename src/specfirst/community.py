"""The files that speak to contributors (issue #58, docs/decisions/ADR-035.md).

Two checks, both run by the unit tests on the files of the checkout:

    form_problems(data)     an issue form (.github/ISSUE_TEMPLATE/*.yml) follows
                            GitHub's syntax for issue forms as far as an issue
                            depends on it, and `required_fields` are fields a
                            reporter cannot leave empty
    owner_problems(...)     .github/CODEOWNERS gives every path that changes only
                            through an ADR to the owner

An issue opened from a form holds one `### <label>` heading per field, in
the order of the form (`headings`): that is what "carries its required
fields" means for a form nobody may submit in a test.
"""

from __future__ import annotations

import re
from fnmatch import fnmatchcase
from pathlib import Path

import yaml

FORMS = ".github/ISSUE_TEMPLATE"
CODEOWNERS = ".github/CODEOWNERS"
OWNER = "@xjw1001001"
# The fields each form of issue #58 must make a reporter fill in.
REQUIRED = {
    "catalog-entry.yml": ("entry", "question", "alternatives", "sources", "probe"),
    "method-semantics.yml": ("method", "computes", "options", "vectors", "sources"),
    "defect.yml": ("command", "output", "expected", "commit", "environment"),
}
_TYPES = ("markdown", "input", "textarea", "dropdown", "checkboxes")
_ID = re.compile(r"^[A-Za-z0-9_-]+$")


def load_form(path: Path) -> object:
    with open(path, encoding="ascii") as handle:
        return yaml.safe_load(handle)


def _fields(data: dict) -> list[dict]:
    body = data.get("body")
    return [item for item in body if isinstance(item, dict)] if isinstance(body, list) else []


def is_required(field: dict) -> bool:
    """Whether GitHub refuses the form while the field is empty. Checkboxes are required
    option by option."""
    if field.get("type") == "checkboxes":
        options = (field.get("attributes") or {}).get("options") or []
        return any(isinstance(o, dict) and o.get("required") is True for o in options)
    return (field.get("validations") or {}).get("required") is True


def headings(data: dict) -> list[str]:
    """The `###` headings of an issue opened from the form: the label of every field."""
    return [str((field.get("attributes") or {}).get("label"))
            for field in _fields(data) if field.get("type") != "markdown"]


def form_problems(data: object, required_fields: tuple[str, ...] = ()) -> list[str]:
    """Why `data` is no usable issue form, or lets a reporter skip a field it must hold."""
    if not isinstance(data, dict):
        return ["the form must be a mapping"]
    problems = []
    for key in ("name", "description"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            problems.append(f"'{key}' is missing or empty")
    if not isinstance(data.get("body"), list) or not data["body"]:
        return [*problems, "'body' must be a list of fields"]
    ids: dict[str, dict] = {}
    labels: set[str] = set()
    for number, field in enumerate(data["body"], start=1):
        where = f"body[{number}]"
        if not isinstance(field, dict) or field.get("type") not in _TYPES:
            problems.append(f"{where}: 'type' must be one of {', '.join(_TYPES)}")
            continue
        kind = field["type"]
        attributes = field.get("attributes")
        if not isinstance(attributes, dict):
            problems.append(f"{where}: 'attributes' is missing")
            continue
        if kind == "markdown":
            if not isinstance(attributes.get("value"), str) or not attributes["value"].strip():
                problems.append(f"{where}: a markdown field needs 'value'")
            continue
        label = attributes.get("label")
        if not isinstance(label, str) or not label.strip():
            problems.append(f"{where}: 'label' is missing or empty")
        elif label in labels:
            problems.append(f"{where}: the label '{label}' is used twice")
        else:
            labels.add(label)
        name = field.get("id")
        if not isinstance(name, str) or not _ID.match(name):
            problems.append(f"{where}: 'id' must be letters, digits, - or _")
        elif name in ids:
            problems.append(f"{where}: the id '{name}' is used twice")
        else:
            ids[name] = field
        if kind in ("dropdown", "checkboxes"):
            options = attributes.get("options")
            if not isinstance(options, list) or not options:
                problems.append(f"{where}: a {kind} field needs 'options'")
            elif kind == "checkboxes" and not all(
                    isinstance(o, dict) and isinstance(o.get("label"), str) for o in options):
                problems.append(f"{where}: every option of a checkboxes field needs 'label'")
    if not ids:
        problems.append("the form has no field to fill in")
    for name in required_fields:
        if name not in ids:
            problems.append(f"the field '{name}' is missing")
        elif not is_required(ids[name]):
            problems.append(f"the field '{name}' is not required: an issue could lack it")
    return problems


# ---- CODEOWNERS ---------------------------------------------------------------------------


def parse_owners(text: str) -> list[tuple[str, tuple[str, ...]]]:
    """The lines of a CODEOWNERS file as (pattern, owners), in the order of the file."""
    rules = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            pattern, *owners = line.split()
            rules.append((pattern, tuple(owners)))
    return rules


def _matches(pattern: str, path: str) -> bool:
    """Whether a CODEOWNERS pattern covers `path` (relative, forward slashes; a folder ends
    with /). The subset this repository uses: a pattern anchored at the root with a leading
    /, a folder with a trailing /, and * within one path segment."""
    want = pattern.strip("/").split("/")
    parts = path.rstrip("/").split("/")
    # A pattern with a / before its end is held to the root, as one with a leading / is.
    starts = [0] if pattern.startswith("/") or len(want) > 1 else range(len(parts))
    for start in starts:
        chunk = parts[start:start + len(want)]
        if len(chunk) != len(want) or not all(
                fnmatchcase(have, wanted) for have, wanted in zip(chunk, want, strict=True)):
            continue
        below = parts[start + len(want):]
        # A wildcard in the last part matches one level: /docs/* owns docs/a.md, not
        # docs/sub/a.md (GitHub Docs, "About code owners").
        if below and any(char in want[-1] for char in "*?["):
            continue
        # A pattern that ends with / names a folder: the path is the folder or lies in it.
        if not pattern.endswith("/") or below or path.endswith("/"):
            return True
    return False


def owners_of(rules: list[tuple[str, tuple[str, ...]]], path: str) -> tuple[str, ...]:
    """The owners of `path`: those of the last pattern that matches it."""
    found: tuple[str, ...] = ()
    for pattern, owners in rules:
        if _matches(pattern, path):
            found = owners
    return found


_PATH = re.compile(r"(?<![\w/.@-])((?:[\w.@-]+/)+[\w.@-]*|[\w-]+\.md)(?![\w/])")


def adr_paths(claude_md: str) -> list[str]:
    """The paths CLAUDE.md says change only through an ADR, and the folder of the ADRs."""
    found: list[str] = []
    for line in claude_md.splitlines():
        if "change only through an ADR" in line:
            found += [m.group(1) for m in _PATH.finditer(line)]
    return sorted(set(found))


def owner_problems(codeowners: str, paths: list[str], owner: str = OWNER) -> list[str]:
    """Why CODEOWNERS does not give each of `paths` to `owner`."""
    rules = parse_owners(codeowners)
    problems = []
    if not paths:
        problems.append("no path to hold the file against")
    for path in paths:
        owners = owners_of(rules, path)
        if not owners:
            problems.append(f"{path}: no line of CODEOWNERS names it")
        elif owner not in owners:
            problems.append(f"{path}: owned by {', '.join(owners)}, not by {owner}")
    for pattern, owners in rules:
        if not owners:
            problems.append(f"{pattern}: a line without an owner takes the owner away")
    return problems
