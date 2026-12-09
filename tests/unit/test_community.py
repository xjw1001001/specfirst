"""The files that speak to contributors (issue #58, ADR-035).

The planted defects: a form that lets a required field stay empty, or lacks
it, or breaks the syntax of issue forms; a CODEOWNERS file that leaves out a
path which changes only through an ADR.
"""

from __future__ import annotations

import copy

import pytest
import yaml

from specfirst import community

POLICY = ("CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md",
          ".github/pull_request_template.md", ".github/CODEOWNERS")
ADVISORY = "https://github.com/xjw1001001/specfirst/security/advisories/new"


def form(root, name):
    return community.load_form(root / community.FORMS / name)


@pytest.mark.parametrize("name", sorted(community.REQUIRED))
def test_each_form_makes_its_fields_required(root, name):
    data = form(root, name)
    assert community.form_problems(data, community.REQUIRED[name]) == []
    # The closing checkbox, the clean-room statement, is required in every form.
    last = data["body"][-1]
    assert last["type"] == "checkboxes" and last["id"] == "clean-room"
    assert community.is_required(last)


def test_an_issue_from_each_form_carries_its_fields(root):
    """What an issue opened from a form holds: a heading per field, in this order."""
    assert community.headings(form(root, "catalog-entry.yml")) == [
        "Entry", "Question", "Alternatives", "A public source per alternative",
        "A probe that tells the alternatives apart", "Anything else", "Clean room"]
    assert community.headings(form(root, "method-semantics.yml")) == [
        "Method", "What it computes", "Options", "Test vectors", "Public sources",
        "Clean room"]
    assert community.headings(form(root, "defect.yml")) == [
        "Command", "Output", "What you expected", "Commit", "Environment", "Clean room"]


def test_the_forms_are_the_three_of_the_issue_and_a_private_route(root):
    names = sorted(path.name for path in (root / community.FORMS).iterdir())
    assert names == ["catalog-entry.yml", "config.yml", "defect.yml", "method-semantics.yml"]
    config = form(root, "config.yml")
    (link,) = config["contact_links"]
    assert link["url"] == ADVISORY
    assert set(link) == {"name", "url", "about"}
    # A label a form names must exist in the repository, or GitHub drops it: these two do.
    labels = {label for name in community.REQUIRED for label in form(root, name)["labels"]}
    assert labels == {"enhancement", "bug"}


def planted(root, name, change):
    data = copy.deepcopy(form(root, name))
    change(data)
    return community.form_problems(data, community.REQUIRED[name])


def field(data, name):
    return next(item for item in data["body"] if item.get("id") == name)


def test_a_form_that_lets_a_required_field_stay_empty_fails(root):
    def optional(data):
        field(data, "probe")["validations"]["required"] = False

    def no_validations(data):
        del field(data, "output")["validations"]

    def removed(data):
        data["body"].remove(field(data, "vectors"))

    assert planted(root, "catalog-entry.yml", optional) == [
        "the field 'probe' is not required: an issue could lack it"]
    assert planted(root, "defect.yml", no_validations) == [
        "the field 'output' is not required: an issue could lack it"]
    assert planted(root, "method-semantics.yml", removed) == ["the field 'vectors' is missing"]


def test_a_form_that_breaks_the_syntax_fails(root):
    def twice(data):
        field(data, "alternatives")["id"] = "question"

    def same_label(data):
        field(data, "alternatives")["attributes"]["label"] = "Question"

    def unknown_type(data):
        field(data, "command")["type"] = "code"

    def no_name(data):
        del data["name"]

    def no_options(data):
        field(data, "clean-room")["attributes"]["options"] = []

    assert "the id 'question' is used twice" in planted(root, "catalog-entry.yml", twice)[0]
    assert "the label 'Question' is used twice" in planted(
        root, "catalog-entry.yml", same_label)[0]
    assert "'type' must be one of" in planted(root, "defect.yml", unknown_type)[0]
    assert planted(root, "defect.yml", no_name) == ["'name' is missing or empty"]
    assert "needs 'options'" in planted(root, "defect.yml", no_options)[0]
    assert community.form_problems([]) == ["the form must be a mapping"]
    assert community.form_problems({"name": "a", "description": "b", "body": [
        {"type": "markdown", "attributes": {"value": "text"}}]}) == [
            "the form has no field to fill in"]


# ---- CODEOWNERS ---------------------------------------------------------------------------


def test_code_owners_cover_what_changes_only_through_an_adr(root):
    claude = (root / "CLAUDE.md").read_text(encoding="ascii")
    paths = community.adr_paths(claude)
    assert paths == ["PLAN.md", "docs/decisions/", "standard/schemas/"]
    owners = (root / community.CODEOWNERS).read_text(encoding="ascii")
    assert community.owner_problems(owners, paths) == []
    # The frozen versions of the standard, and a file inside each path.
    with open(root / "standard" / "versions.yaml", encoding="ascii") as handle:
        versions = yaml.safe_load(handle)
    frozen = [f"standard/{name}/" for name in versions["catalogs"]]
    frozen += [f"standard/houses/{name}/" for name in versions["houses"]]
    assert len(frozen) >= 6 and all((root / path).is_dir() for path in frozen)
    inside = ["standard/schemas/decision-record.schema.json", "docs/decisions/ADR-000.md",
              "standard/versions.yaml", ".github/CODEOWNERS", ".github/workflows/ci.yml",
              "third_party/sources.yaml", "LICENSE"]
    assert community.owner_problems(owners, sorted(set(frozen)) + inside) == []


def test_a_codeowners_file_that_leaves_a_path_out_fails(root):
    owners = (root / community.CODEOWNERS).read_text(encoding="ascii")
    paths = community.adr_paths((root / "CLAUDE.md").read_text(encoding="ascii"))
    without = "\n".join(line for line in owners.splitlines() if not line.startswith("/standard/"))
    assert community.owner_problems(without, paths) == [
        "standard/schemas/: no line of CODEOWNERS names it"]
    other = owners.replace("/PLAN.md            @xjw1001001", "/PLAN.md            @someone")
    assert community.owner_problems(other, paths) == [
        "PLAN.md: owned by @someone, not by @xjw1001001"]
    # A later line without an owner takes the owner away: the last match wins.
    unowned = owners + "/standard/schemas/\n"
    assert community.owner_problems(unowned, paths) == [
        "standard/schemas/: no line of CODEOWNERS names it",
        "/standard/schemas/: a line without an owner takes the owner away"]
    assert community.owner_problems(owners, []) == ["no path to hold the file against"]


def test_patterns_match_as_github_reads_them():
    rules = community.parse_owners(
        "# comment\n*.md @docs\n/standard/ @owner\n/PLAN.md @owner  # the plan\n"
        "docs/decisions/ @owner\n/kits/*/kit.yaml @kits\n")
    assert community.owners_of(rules, "PLAN.md") == ("@owner",)
    assert community.owners_of(rules, "README.md") == ("@docs",)
    assert community.owners_of(rules, "docs/state/base.md") == ("@docs",)
    assert community.owners_of(rules, "docs/decisions/ADR-001.md") == ("@owner",)
    assert community.owners_of(rules, "standard/catalog@3/catalog.yaml") == ("@owner",)
    assert community.owners_of(rules, "src/standard/x.py") == ()
    assert community.owners_of(rules, "kits/cdiscpilot01/kit.yaml") == ("@kits",)
    assert community.owners_of(rules, "kits/a/b/kit.yaml") == ()
    assert community.owners_of(rules, "src/specfirst/cli.py") == ()
    # A wildcard at the end matches one level only.
    one_level = community.parse_owners("/standard/* @owner\n")
    assert community.owners_of(one_level, "standard/versions.yaml") == ("@owner",)
    assert community.owners_of(one_level, "standard/schemas/ard.schema.json") == ()


# ---- the policy texts ---------------------------------------------------------------------


@pytest.mark.parametrize("name", POLICY)
def test_the_policy_files_name_the_owner_by_account_only(root, name):
    text = (root / name).read_text(encoding="ascii")
    assert "@" not in text.replace("@xjw1001001", "").replace("catalog@", "").replace(
        "open-default@", ""), "an address, or another account"
    assert "xjw1001001" in text or name.endswith("pull_request_template.md")


def test_the_contributor_guide_states_the_rules_of_the_issue(root):
    text = (root / "CONTRIBUTING.md").read_text(encoding="ascii")
    for needed in ("Public sources only", "third_party/SOURCES.md", "No study data",
                   "ASCII only", "Signed-off-by", "git commit -s",
                   "https://developercertificate.org/", "make test", "specfirst gate <wp>",
                   "scripts/clean_clone_gate.sh <wp>", "docs/decisions/ADR-nnn.md",
                   "docs/lessons.md", "SECURITY.md", "CODE_OF_CONDUCT.md"):
        assert needed in text, needed


def test_the_security_policy_sends_a_leak_to_a_private_report(root):
    text = (root / "SECURITY.md").read_text(encoding="ascii")
    assert ADVISORY in text
    assert "Do not open a public issue" in text
    for needed in ("A leak of data", "A credential", "private vulnerability reporting"):
        assert needed in text, needed


def test_the_pull_request_template_asks_for_gate_review_and_adr(root):
    text = (root / ".github" / "pull_request_template.md").read_text(encoding="ascii")
    for needed in ("scripts/clean_clone_gate.sh <wp>", "docs/reports/<wp>.review.md",
                   "docs/decisions/ADR-nnn.md", "standard/schemas/", "docs/lessons.md",
                   "third_party/SOURCES.md", "git commit -s"):
        assert needed in text, needed
