"""The checks of `specfirst gate read-2b` (issues #46, #51 and #44;
docs/decisions/ADR-031.md).

Gate of the part: every run record names the exact units it was made with,
the inputs it got and what its builder opened; a person's inputs come from
gold by a fixed rule; and gold has no influence on a task. The kit is kit 4
of the seed of the gate gen-2a, the kit of read-2a (specfirst.harness.gate:
its scratch folder and its helpers are shared). No check calls a model.

    unit hashes     every unit of the catalog, `core` and `machine`: one line of a
                    reading note changes one hash; a line ending changes none; a
                    stale record is not current; the pairing rule
    person inputs   the kit holds inputs/person/, as the fixed rule gives them
                    from gold; a derived value, another key, another file are
                    refused by the check of the generator
    input sets      docs, person, extra:shells on the kit: what each adds; an item
                    outside the registry is refused
    allow list      every file of the kit by kind, taken or refused, per stage
    scrambled gold  the task of the kit and of its scrambled copy are the same
                    bytes, for each stage and set; the same reader writes the
                    same files on both
    trace           what the steps before a run open; what is sealed is found
    run record      arm S and arm R with the stub reader: record version 2
    kept dry run    the kept run of arm R: its unit hashes in its binding file,
                    current or not; its task is the task of the scrambled copy

Each check first shows that it fails on what it is for (rule R5).
"""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable
from pathlib import Path

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile import versions
from specfirst.gen import documents as gendocs
from specfirst.gen import kits as genkits
from specfirst.gen import person as genperson
from specfirst.harness import adapter, binding, gate, leak, record, runs, trace, units
from specfirst.harness import task as tasks
from specfirst.machine.canonical import sha256_file

Out = Callable[[str], None]
UNIT = "mod-ae-emergence"
ENTRY = "ae.teae.end"  # an entry of UNIT alone
# The stages, conditions and input sets the proofs run on.
CASES = (("C", "notes", "docs"), ("C", "notes", "person"), ("C", "notes", "extra:shells"),
         ("T", "catalog", "docs"))


def _copy_standard(root: Path, target: Path) -> Path:
    """A copy of the parts of the checkout that a unit hash reads."""
    parts = (versions.VERSIONS, versions.relative(versions.DEFAULT_CATALOG),
             versions.relative(versions.DEFAULT_HOUSE), tasks.SKILLS,
             *units.SHARED[units.MACHINE])
    shutil.rmtree(target, ignore_errors=True)
    for part in parts:
        if (root / part).is_dir():
            shutil.copytree(root / part, target / part,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            (target / part).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / part, target / part)
    return target


def _all_hashes(root: Path) -> dict[str, str]:
    catalog, house = units.pair(root)
    made = units.hashes(root, tuple(catalog.units), catalog, house)
    return {**made["units"], units.CORE: made[units.CORE], units.MACHINE: made[units.MACHINE]}


def _changed(before: dict[str, str], root: Path) -> list[str]:
    after = _all_hashes(root)
    return sorted(name for name in before if before[name] != after[name])


def _is(out: Out, name: str, found: object, wanted: object) -> bool:
    """A planted change counts when it has exactly the effect it is for."""
    out(f"  planted, {name}: " + (f"as it must be ({found})" if found == wanted
                                   else f"NOT as it must be: {found}, not {wanted}"))
    return found == wanted


# ---- unit hashes (issue #46) --------------------------------------------------------------


def unit_hashes(root: Path, out: Out) -> bool:
    before = _all_hashes(root)
    for name, value in before.items():
        out(f"{value}  {name}")
    distinct = len(set(before.values())) == len(before)
    out(f"{len(before)} hashes of {versions.DEFAULT_CATALOG} with {versions.DEFAULT_HOUSE}: "
        + ("each its own" if distinct else "NOT each its own"))
    copy_of = _copy_standard(root, gate._scratch() / "units")
    same = _all_hashes(copy_of) == before
    out("a copy of the standard, the skills and the machine in another folder: "
        + ("the same hashes" if same else "OTHER hashes"))
    catalog = catalogs.load(catalogs.default_dir(copy_of))
    note = catalog.directory / str(catalog.entries[ENTRY].reading)
    planted = []
    # The same units in another version of the standard (review of read-2b, H1).
    nxt = _next_version(copy_of, before)
    out("the same pair under other folder names, saying another version, its skills "
        "rendered from it: " + ("the same hashes of every unit" if not nxt else
                               f"OTHER hashes: {nxt}"))
    with open(_next_note(copy_of), "a", encoding="ascii", newline="\n") as handle:
        handle.write("One more line of the note.\n")
    planted.append(_is(out, f"in that version, one line more in the reading note of {ENTRY}: "
                       "hashes that change", _next_version(copy_of, before, again=True),
                       [UNIT]))
    # Line endings: the hash is the same on every clone (acceptance 1).
    for path in sorted(copy_of.rglob("*")):
        if path.is_file() and path.suffix in (".yaml", ".md", ".py", ".json"):
            path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    planted.append(_is(out, "every text file with CRLF line endings: hashes that change",
                       _changed(before, copy_of), []))
    planted.append(_is(out, "the same file hashed by its raw bytes (the defect the rule "
                       "is for): differs", units.file_sha256(note) != sha256_file(note), True))
    # One line of one unit's knowledge (acceptance 2).
    with open(note, "a", encoding="ascii", newline="\n") as handle:
        handle.write("One more line of the note.\n")
    planted.append(_is(out, f"one line more in the reading note of {ENTRY} ({UNIT}): hashes "
                       "that change", _changed(before, copy_of), [UNIT]))
    skill = copy_of / tasks.SKILLS / tasks.CORE / "SKILL.md"
    with open(skill, "a", encoding="ascii", newline="\n") as handle:
        handle.write("One more line.\n")
    planted.append(_is(out, "one line more in the core-reader skill: hashes that change",
                       _changed(before, copy_of), sorted([units.CORE, UNIT])))
    machine = copy_of / units.SHARED[units.MACHINE][1] / "canonical.py"
    with open(machine, "a", encoding="ascii", newline="\n") as handle:
        handle.write("# one more line\n")
    planted.append(_is(out, "one line more in a file of the machine: hashes that change",
                       _changed(before, copy_of), sorted([units.CORE, units.MACHINE, UNIT])))
    # A stale record (acceptance 3), and the pairing rule (item 4).
    made = {"record": record.RECORD, "run": "planted", "arm": "R", "stage": "C",
            "condition": "notes", "units": {UNIT: before[UNIT]},
            units.CORE: before[units.CORE], units.MACHINE: before[units.MACHINE],
            "inputs": {"selection": tasks.DOCS.selection},
            "reader": {"model": record.MODEL, "adapter": "claude-code"}}
    now = units.currency(root, made)
    out(f"a record made now: {now}")
    stale = {**made, "units": {UNIT: "0" * 64}}
    planted.append(_is(out, "a record with a stale hash of its unit", units.currency(
        root, stale)[UNIT], units.NOT_CURRENT))
    planted.append(_is(out, "a record of version 1, which holds no hash", units.currency_lines(
        root, {"record": 1, "run": "old"}), ["run old: record version 1 holds no unit hash: "
                                             "not current"]))
    out(f"two records of the same unit, core, machine, selection and model: "
        f"{units.pairing_line(made, dict(made), UNIT)}")
    for name, other in (
            ("another unit hash", stale),
            ("another machine", {**made, units.MACHINE: "0" * 64}),
            ("another input selection", {**made, "inputs": {"selection": "person/outputs,start"}}),
            ("another model", {**made, "reader": {**made["reader"],
                                                  "model": "claude-sonnet-5-5"}}),
            ("the stub reader", {**made, "reader": {**made["reader"], "adapter": "stub"}}),
            ("another arm", {**made, "arm": "S"}),
            ("a record of version 1", {"record": 1})):
        found = units.pairing(made, other, UNIT)
        planted.append(gate._holds(out, f"a pair with {name}: not comparable", found))
    return distinct and same and not nxt and set(now.values()) == {units.CURRENT} and all(
        planted) and units.pairing(made, dict(made), UNIT) == []


NEXT = "99"  # the number of the version the copy says it is


def _next_dirs(copy_of: Path) -> tuple[Path, Path, Path]:
    return (copy_of / "next" / "standard" / f"catalog@{NEXT}",
            copy_of / "next" / "standard" / "houses" / f"open-default@{NEXT}",
            copy_of / "next" / "skills")


def _next_note(copy_of: Path) -> Path:
    catalog_dir, _, _ = _next_dirs(copy_of)
    entry = catalogs.load(catalog_dir).entries[ENTRY]
    return catalog_dir / str(entry.reading)


def _next_version(copy_of: Path, before: dict[str, str], again: bool = False) -> list[str]:
    """The units whose hash in a copy of the default pair under other folder names, that
    says it is another version and whose skills name it, differs from `before`. The copy
    is made from the checkout's pair (`copy_of` holds it) unless `again`."""
    catalog_dir, house_dir, skills_dir = _next_dirs(copy_of)
    if not again:
        catalog, house = units.pair(copy_of)
        shutil.rmtree(copy_of / "next", ignore_errors=True)
        shutil.copytree(catalog.directory, catalog_dir)
        shutil.copytree(house.directory, house_dir)
        shutil.copytree(copy_of / tasks.SKILLS, skills_dir)
        index = catalog_dir / "catalog.yaml"
        index.write_text(index.read_text(encoding="ascii").replace(
            f"version: {catalog.version}", f"version: {NEXT}", 1), encoding="ascii",
            newline="\n")
        for skill in sorted(skills_dir.glob("*/SKILL.md")):
            skill.write_text(skill.read_text(encoding="ascii").replace(
                f"{catalog.name} {catalog.version} and", f"{catalog.name} {NEXT} and").replace(
                f"version {catalog.version} and", f"version {NEXT} and").replace(
                house.label, f"open-default@{NEXT}"), encoding="ascii", newline="\n")
    catalog = catalogs.load(catalog_dir)
    house = houses.load(house_dir)
    # The units alone: the copy holds the standard and the skills, not the machine (review
    # of read-2b, pass 2, P2-H1).
    found = {name: units.unit_hash(copy_of / "next", name, catalog, house)
             for name in catalog.units}
    return sorted(name for name in found if found[name] != before[name])


# ---- a person's inputs (issue #51, item 2) ------------------------------------------------


def _person_problems(root: Path, kit_dir: Path, name: str,
                     change: Callable[[Path], None], whole: bool = False) -> list[str]:
    """What the check of the generator says of the person's inputs of a copy of the kit
    with one of them changed. `whole`: the whole check (`kits.check`), with the hash of
    the changed file written into kit.yaml, so that the check of the inputs is the one
    that finds it (lesson 9); otherwise the part of it that holds the inputs
    (`person.problems`, which `kits.check` calls)."""
    from specfirst.gen import design as designs

    copy_of = gate._scratch() / "kits-person" / name
    shutil.rmtree(copy_of, ignore_errors=True)
    shutil.copytree(kit_dir, copy_of)
    change(copy_of)
    manifest = genkits.read_manifest(copy_of)
    if not whole:
        return [f"person inputs: {problem}" for problem in genperson.problems(
            copy_of, designs.load(copy_of / "gold" / "design.yaml"),
            manifest.get("outputs") or [], genkits.read_decisions(copy_of))]
    manifest["files"] = genkits.all_files(copy_of)
    genkits.write_manifest(copy_of, manifest)
    return [problem for problem in genkits.check(root, copy_of, mutation=False)
            if problem.startswith("person inputs:")]


def _start(change: Callable[[dict], None]) -> Callable[[Path], None]:
    def edit(copy_of: Path) -> None:
        data = genperson.read(copy_of, "start")
        change(data)
        (copy_of / genperson.START).write_text(genperson.text_of("start", data),
                                               encoding="ascii", newline="\n")
    return edit


def _answer(question: str, value: object) -> Callable[[dict], None]:
    def change(data: dict) -> None:
        next(item for item in data["answers"] if item["question"] == question)["answer"] = value
    return change


def person_inputs(root: Path, out: Out) -> bool:
    folder = gate._kit(root)
    manifest = genkits.read_manifest(folder)
    out(f"kit {manifest['id']}, generator {manifest['generator']}:")
    for name, path in genperson.FILES.items():
        out(f"  {path} ({sha256_file(folder / path)[:16]}): "
            + json.dumps(genperson.read(folder, name), sort_keys=True))
    found = [problem for problem in genkits.check(root, folder, mutation=False)]
    for problem in found:
        out(f"  {problem}")
    out("the check of the generator on the kit: " + ("no problem" if not found else
                                                    f"{len(found)} problems"))

    def more(copy_of: Path) -> None:
        (copy_of / genperson.FOLDER / "notes.yaml").write_text("subjects: 254\n",
                                                               encoding="ascii")

    def other_output(copy_of: Path) -> None:
        data = genperson.read(copy_of, "outputs")
        data["outputs"].append({"id": "tfl-ae-soc-pt", "unit": "tfl-ae-soc-pt"})
        (copy_of / genperson.OUTPUTS).write_text(genperson.text_of("outputs", data),
                                                 encoding="ascii", newline="\n")

    def kit_id(copy_of: Path) -> None:
        data = genperson.read(copy_of, "outputs")
        data["outputs"][0]["id"] = "Out_AESUM"  # the kit's own name of the output
        (copy_of / genperson.OUTPUTS).write_text(genperson.text_of("outputs", data),
                                                 encoding="ascii", newline="\n")

    planted = [
        gate._holds(out, "a start.yaml whose data cutoff is a date read from the records", [
            p for p in _person_problems(root, folder, "cut", _start(_answer(
                "data_cut", "2024-05-17")), whole=True) if "is a derived value" in p]),
        gate._holds(out, "a start.yaml with fewer analysis sets than the design plans", [
            p for p in _person_problems(root, folder, "sets", _start(_answer(
                "analysis_sets", ["SAFETY"]))) if "is a derived value" in p]),
        gate._holds(out, "a start.yaml with a count in place of the analysis sets", [
            p for p in _person_problems(root, folder, "count", _start(_answer(
                "analysis_sets", 254))) if "not a list of names" in p]),
        gate._holds(out, "a start.yaml with one key more (a number of subjects)", [
            p for p in _person_problems(root, folder, "key", _start(
                lambda data: data.update(subjects=254))) if "not exactly" in p]),
        gate._holds(out, "a start.yaml with one question more", [
            p for p in _person_problems(root, folder, "question", _start(
                lambda data: data["answers"].append(
                    {"question": "n", "text": "How many subjects?", "answer": "254"})))
            if "not the fixed list" in p]),
        gate._holds(out, "one file more in inputs/person/", [
            p for p in _person_problems(root, folder, "file", more)
            if "not a person input" in p]),
        gate._holds(out, "an outputs.yaml with an output that gold does not plan", [
            p for p in _person_problems(root, folder, "outputs", other_output)
            if "gold plans" in p]),
        gate._holds(out, "an outputs.yaml that names an output by the kit's own name, not "
                    "by its output ID (issue #38)", [
                        p for p in _person_problems(root, folder, "outputid", kit_id)
                        if "is not an output ID" in p]),
    ]
    # The kit is held to the generator of the checkout, which writes inputs/person/ (from
    # read-2b.1); a name that starts with read-2b failed every kit after the bump to
    # gen-1b.1 (gen-3b, tests/unit/test_gate2b.py). Said when it is not
    # (i40.person-inputs-cause).
    current = manifest["generator"] == genkits.GENERATOR
    if not current:
        out(f"  kit {manifest['id']} is of generator {manifest['generator']}, the checkout "
            f"writes {genkits.GENERATOR}")
    return not found and current and all(planted)


# ---- the input sets and the allow list (issues #51 and #44, item 1) -----------------------


def input_sets(root: Path, out: Out) -> bool:
    folder = gate._kit(root)
    where = gate._scratch() / "tasks-sets"
    made = {name: tasks.build(root, folder, where, inputs=name)
            for name in ("docs", "person", "extra:shells")}
    passed = True
    for name, task in made.items():
        found = tasks.problems(task.folder, folder, "C", name)
        added = sorted(set(task.manifest) - set(made["docs"].manifest))
        out(f"input set {name}: task {task.id}, {len(task.manifest)} files, selection "
            f"{task.inputs.selection}; more than docs: {added or 'nothing'}; "
            + ("only what a task of the set holds" if not found else "; ".join(found[:3])))
        passed = passed and not found
    docs = made["docs"]
    legacy = {tasks.DOCUMENTS[doc]: sha256_file(folder / tasks.DOCUMENTS[doc])
              for doc in ("protocol", "sap")}
    for tree in ("inputs/house", tasks.SDTM):
        legacy.update({path.relative_to(folder).as_posix(): sha256_file(path)
                       for path in sorted((folder / tree).rglob("*")) if path.is_file()})
    same = {path: sha for path, sha in docs.manifest.items()
            if path.startswith("inputs/")} == legacy
    plain = tasks.build(root, folder, gate._scratch() / "tasks-sets-plain")
    out("the set docs: the files of the kit that the builder before the input sets took "
        "(the two documents, the house tree, the SDTM tree), no other: "
        + ("yes" if same else "NO") + "; the task built without naming a set: "
        + ("the same task" if plain.id == docs.id else "ANOTHER task"))
    text = (docs.folder / tasks.TASK_FILE).read_text(encoding="ascii")
    silent = "inputs/person" not in text and "inputs/extra" not in text
    out("TASK.md of the set docs says nothing of a person's inputs: "
        + ("yes" if silent else "NO"))

    def refused(given: str) -> list[str]:
        try:
            runs.run(root, folder, "S", gate._scratch() / "tasks",
                     gate._scratch() / "runs-refused", inputs=given)
        except runs.RunError as error:
            return [str(error)]
        return []

    sha = "0" * 64
    held = {"set": "person", "selection": "person/outputs,start",
            "items": [{"name": "outputs", "sha256": sha}, {"name": "nonsense", "sha256": sha}]}
    hidden = gate._scratch() / "tasks-sets-hidden"
    shutil.copytree(docs.folder, hidden, dirs_exist_ok=True)
    shutil.copyfile(folder / genperson.START, hidden / tasks.KNOWLEDGE / "x.md")
    planted = [
        gate._holds(out, "a run with an item outside the registry", refused("extra:nonsense")),
        gate._holds(out, "a run of the set extra that names no item", refused("extra")),
        gate._holds(out, "a run with an extra the kit has no file for", [
            problem for problem in _build_problems(root, folder, "extra:define")]),
        gate._holds(out, "a record with an item outside the registry",
                    tasks.inputs_problems(held)),
        gate._holds(out, "a task of the set docs that holds a person's input",
                    tasks.problems(made["person"].folder, folder, "C", "docs")),
        gate._holds(out, "a task of the set docs with the bytes of start.yaml under "
                    "another name", tasks.problems(hidden, folder, "C", "docs")),
        gate._holds(out, "a task of the set person that holds a shell",
                    tasks.problems(made["extra:shells"].folder, folder, "C", "person")),
    ]
    return passed and same and silent and plain.id == docs.id and all(planted) and not (
        gate._scratch() / "runs-refused").exists()


def _build_problems(root: Path, kit_dir: Path, inputs: str) -> list[str]:
    try:
        tasks.build(root, kit_dir, gate._scratch() / "tasks-refused", inputs=inputs)
    except tasks.TaskError as error:
        return [str(error)]
    return []


# The kinds a task takes, by stage and input set (ADR-031, decision 9).
TAKEN = {("C", "docs"): {"documents", "house", "sdtm"},
         ("C", "person"): {"documents", "house", "sdtm", "person"},
         ("C", "extra:shells"): {"documents", "house", "sdtm", "person", "shells"},
         ("T", "docs"): {"documents", "house", "adam"}}
NEVER = {"manifest", "twin", "gold_decisions", "answers", "specs", "design", "results"}


def allow_list(root: Path, out: Out) -> bool:
    folder = gate._kit(root)
    files = genkits.read_manifest(folder)["files"]
    passed = True
    for stage, _, inputs in CASES:
        plan = tasks.considered(files, stage, tasks.parse_inputs(inputs))
        kinds = tasks.counts(plan)
        unknown = sorted(item.path for item in plan
                         if item.kind in (tasks.OTHER, "inputs_other"))
        held = set(kinds["taken"]) == TAKEN[(stage, inputs)] and NEVER <= set(
            kinds["refused"]) and kinds["taken"]["documents"] == 2
        out(f"stage {stage}, input set {inputs}: {len(plan)} files considered; taken "
            f"{kinds['taken']}; refused {kinds['refused']}"
            + (f"; of no known kind: {unknown}" if unknown else "")
            + ("" if held else f"; NOT the kinds the list takes ({sorted(TAKEN[(stage, inputs)])})"
               f" or does not refuse all of {sorted(NEVER)}"))
        passed = passed and not unknown and held and len(plan) == len(files) + 1
    planted_plan = tasks.considered([*files, "notes/todo.txt", "inputs/docs/extra.md",
                                     "gold/data/adam/work/adsl.parquet"], "T")
    refused = {item.path: item.kind for item in planted_plan if not item.target}
    planted = [
        _is(out, "a file of the kit outside every known folder", refused.get(
            "notes/todo.txt"), tasks.OTHER),
        _is(out, "a third file in inputs/docs/", refused.get("inputs/docs/extra.md"),
            "inputs_other"),
        _is(out, "a Parquet file below the folder of gold's ADaM, at stage T", refused.get(
            "gold/data/adam/work/adsl.parquet"), "gold_other"),
    ]
    return passed and all(planted)


# ---- the scrambled-gold proof (issue #44, item 2) -----------------------------------------


def scrambled(root: Path, out: Out) -> bool:
    folder = gate._kit(root)
    passed = True
    planted = []
    for number, (stage, condition, inputs) in enumerate(CASES):
        copy_of = gate._scratch() / "kits-scrambled" / f"case-{number}" / "kit"
        shutil.rmtree(copy_of.parent, ignore_errors=True)
        leak.scramble(folder, copy_of, stage, inputs)
        own = leak.scramble_problems(folder, copy_of, stage, inputs)
        changed, same = leak.changed_count(folder, copy_of)
        where = gate._scratch() / "tasks-scrambled" / f"case-{number}"
        found = leak.same_task(root, folder, copy_of, where, stage, condition, inputs)
        task = tasks.build(root, copy_of, where / "again", stage, condition, inputs)
        out(f"stage {stage}, condition {condition}, input set {inputs}: the scrambled copy "
            f"changes {changed} files of the kit and leaves the {same} the task takes"
            + ("" if not own else f" (NOT a scrambled copy: {own[0]})")
            + f"; task {task.id} from both: "
            + ("the same bytes, file for file" if not found else "; ".join(found[:3])))
        passed = passed and not own and not found and changed > 0
        leaky = leak.same_task(root, folder, copy_of, where / "leaky", stage, condition, inputs,
                               build=leak.leaky_build)
        planted.append(_is(out, f"a builder that copies one statement of gold into TASK.md "
                           f"(stage {stage}, {inputs}): the files that differ",
                           [line.split(":")[0] for line in leaky], [tasks.TASK_FILE]))
    first = genkits.read_decisions(folder)
    second = genkits.read_decisions(gate._scratch() / "kits-scrambled" / "case-0" / "kit")
    moved = sum(1 for one, two in zip(first, second, strict=True)
                if one["statement"] != two["statement"])
    answers = [gendocs.read_oracle(path).get("answers") or [] for path in (
        folder, gate._scratch() / "kits-scrambled" / "case-0" / "kit")]
    told = sum(1 for one, two in zip(*answers, strict=True) if one["answer"] != two["answer"])
    out(f"the scrambled copy: {moved} of {len(first)} gold records have another statement, "
        f"{told} of {len(answers[0])} answers of the oracle are changed")
    plain = gate._scratch() / "kits-scrambled" / "plain" / "kit"
    shutil.rmtree(plain.parent, ignore_errors=True)
    shutil.copytree(folder, plain)
    planted.append(gate._holds(out, "a copy that scrambles nothing, given as the scrambled "
                               "copy", leak.scramble_problems(folder, plain)))
    # The same reader on both: the stub acts by its plan, whatever the kit says.
    copy_of = gate._scratch() / "kits-scrambled" / "case-0" / "kit"
    keys = tasks.build(root, folder, gate._scratch() / "tasks").keys
    plan = gate.stub_plan(folder, keys, gate._scratch() / "stub-scrambled")
    made = {}
    for name, kit_dir in (("kit", folder), ("scrambled", copy_of)):
        made[name] = runs.run(
            root, kit_dir, "R", gate._scratch() / f"tasks-on-{name}", gate._scratch() / "runs",
            reader=adapter.stub_reader(), budget=record.kept_budget("R"),
            env={"SPECFIRST_STUB_PLAN": str(plan)}, name=f"R-on-{name}")
    outs = {name: run.folder / runs.WORKSPACE / tasks.OUT for name, run in made.items()}
    differ = leak.same_outputs(outs["kit"], outs["scrambled"])
    out(f"the stub reader with one plan on the kit and on its scrambled copy: task "
        f"{made['kit'].record['task']['id']} and {made['scrambled'].record['task']['id']}; "
        f"out/ {sorted(leak.out_files(outs['kit']))}: "
        + ("the same bytes" if not differ else "; ".join(differ)))
    changed_out = gate._scratch() / "out-changed"
    shutil.copytree(outs["scrambled"], changed_out, dirs_exist_ok=True)
    with open(changed_out / "decisions.jsonl", "a", encoding="ascii") as handle:
        handle.write("{}\n")
    planted.append(gate._holds(out, "an output file with one line more on the scrambled copy",
                               leak.same_outputs(outs["kit"], changed_out)))
    return (passed and moved == len(first) and told == len(answers[0]) and not differ
            and made["kit"].passed and all(planted)
            and made["kit"].record["task"] == made["scrambled"].record["task"])


# ---- the trace (issue #44, items 3 and 4) -------------------------------------------------


def traced(root: Path, out: Out) -> bool:
    folder = gate._kit(root)
    files = genkits.read_manifest(folder)["files"]
    where = gate._scratch() / "tasks-trace"
    passed = True
    for stage, condition, inputs in CASES:
        with trace.recording() as events:
            task = tasks.build(root, folder, where, stage, condition, inputs)
        gold = {path for path in task.taken if path.startswith("gold/")}
        found = trace.examine(events, folder, gold, apart=(where,))
        out(f"the builder, stage {stage}, input set {inputs}: {len(events)} events; "
            f"{found['kit']} files of the kit opened (kit.yaml and the {len(task.taken)} "
            f"taken), of gold {found['gold']}; "
            + ("nothing else of gold, nothing of the twin, nothing beside the kit"
               if not found["problems"] else "; ".join(found["problems"][:3])))
        passed = passed and not found["problems"] and found["kit"] == len(task.taken) + 1 and (
            found["gold"] == sorted(gold))
    made = runs.run(root, folder, "S", gate._scratch() / "tasks", gate._scratch() / "runs",
                    seed=gate.SEED, name="S-traced")
    opened = made.record["inputs"]["trace"]
    out(f"the steps before a run of arm S, in its record: {opened}")
    passed = passed and made.passed and opened["gold"] == [trace.ORACLE] and not (
        opened["problems"] or opened["sealed"])
    twin = next(path for path in sorted(files) if path.startswith("twin/"))
    beside = folder.parent / "kit-sealed"
    beside.mkdir(exist_ok=True)
    (beside / genkits.MANIFEST).write_text("kit: 1\n", encoding="ascii")
    seed_dir = gate._scratch() / "seed"
    seed_dir.mkdir(exist_ok=True)
    (seed_dir / "seed.txt").write_text("a seed\n", encoding="ascii")
    plants: tuple[tuple[str, str, Callable[[], object]], ...] = (
        ("a step that opens a file of the twin", "twin:", lambda: (folder / twin).read_bytes()),
        ("a step that opens the gold decisions", "gold: opened",
         lambda: (folder / "gold" / "decisions.jsonl").read_text(encoding="ascii")),
        ("a step that lists gold/", "gold: listed", lambda: sorted((folder / "gold").iterdir())),
        ("a step that lists the twin", "twin: listed",
         lambda: sorted((folder / "twin").rglob("*.json"))),
        ("a step that opens another kit beside the kit", "beside the kit:",
         lambda: (beside / genkits.MANIFEST).read_text(encoding="ascii")),
        ("a step that opens the seed file", "seed:",
         lambda: (seed_dir / "seed.txt").read_text(encoding="ascii")),
    )
    planted = []
    try:
        for name, words, step in plants:
            with trace.recording() as events:
                tasks.build(root, folder, where)
                step()
            found = trace.examine(events, folder, set(), {"seed": seed_dir}, apart=(where,))
            planted.append(gate._holds(out, name, [problem for problem in found["problems"]
                                                   if problem.startswith(words)]))
    finally:
        shutil.rmtree(beside, ignore_errors=True)  # no other check may meet it as a kit
    with trace.recording() as events:
        tasks.build(root, folder, where, "T", "catalog")
    planted.append(gate._holds(out, "the builder of stage T held against the list of stage C",
                               trace.examine(events, folder, set())["problems"]))
    return passed and all(planted)


# ---- the run record (record version 2) ----------------------------------------------------


def records(root: Path, out: Out) -> bool:
    folder = gate._kit(root)
    passed = True
    made = {}
    for name in ("docs", "person", "extra:shells"):
        run = runs.run(root, folder, "S", gate._scratch() / "tasks", gate._scratch() / "runs",
                       seed=gate.SEED, name=f"S-{name.replace(':', '-')}", inputs=name)
        made[name] = run
        rec = run.record
        for line in runs.input_lines(rec):
            out(f"arm S, {name}:{line}")
        now = units.currency(root, rec)
        found = [*tasks.inputs_problems(rec["inputs"]), *rec["inputs"]["trace"]["problems"]]
        passed = passed and run.passed and rec["record"] == record.RECORD == 2 and not found and (
            set(now.values()) == {units.CURRENT}
            and set(rec["units"]) == set(rec["task"]["units"])
            and rec["inputs"]["selection"] == tasks.parse_inputs(name).selection)
    unit = made["docs"].record["task"]["units"][0]
    out(units.pairing_line(made["docs"].record, made["person"].record, unit))
    told = json.loads((made["person"].folder / runs.TASK_JSON).read_text(encoding="ascii"))
    out(f"task.json of the run of the set person: inputs {told['inputs']}")
    planted = [
        gate._holds(out, "the score of the set docs paired with that of the set person",
                    units.pairing(made["docs"].record, made["person"].record, unit)),
        gate._holds(out, "a record of version 1 given as a kept run", [
            problem for problem in runs.kept_problems(
                {**made["docs"].record, "record": 1}, made["docs"].folder)
            if problem.startswith("record:")]),
        gate._holds(out, "a record of the set person given as the dry run", [
            problem for problem in runs.kept_problems(made["person"].record,
                                                      made["person"].folder)
            if problem.startswith("inputs:")]),
    ]
    return passed and all(planted) and told["inputs"]["set"] == "person"


# ---- the kept dry run (issue #46, acceptance 4; issue #44, item 2) ------------------------


def kept(root: Path, out: Out) -> bool:
    folder = gate._kit(root)
    kept_runs = gate.kept_runs()
    if not kept_runs:
        out("no dry run of arm R is kept")
        return False
    copy_of = gate._scratch() / "kits-scrambled" / "kept" / "kit"
    shutil.rmtree(copy_of.parent, ignore_errors=True)
    leak.scramble(folder, copy_of)
    passed = True
    planted = []
    for path in kept_runs:
        made = json.loads((path / runs.RUN_JSON).read_text(encoding="ascii"))
        told = json.loads((path / runs.TASK_JSON).read_text(encoding="ascii"))
        bound = binding.read(path) or {}
        out(f"kept run {path.name}: record version {made.get('record')}, binding format "
            f"{bound.get('binding')}, selection {(made.get('inputs') or {}).get('selection')}")
        same = all(bound.get(name) and bound.get(name) == made.get(name)
                   for name in binding.HASHES)
        out("  the hashes of its units, of core and of machine in binding.json are those of "
            "its record: " + ("yes" if same else "NO"))
        for line in units.currency_lines(root, made):
            out(f"  {line}")
        task = tasks.build(root, copy_of, gate._scratch() / "tasks-kept-scrambled",
                           made["stage"], made["condition"], runs.kept_inputs(made))
        found = binding.task_problems(made, told, task.manifest, bound)
        found += binding.output_problems(
            made, path, runs.WORKSPACE, adapter.TRANSCRIPT,
            gendocs.read_oracle(folder).get("answers") or [],
            set(catalogs.load(catalogs.default_dir(root)).entries))
        out(f"  its task built from the scrambled copy of the kit ({task.id}): "
            + ("NOT the task it read" if any(problem.startswith(("task:", "binding:"))
                                             for problem in found) else "the task it read")
            + "; its out/ written again from its transcript (with the kit's own oracle): "
            + ("the files it wrote" if not found else "; ".join(found[:3])))
        passed = passed and same and not found and made.get("record") == record.RECORD
        leaky = leak.leaky_build(root, copy_of, gate._scratch() / "tasks-kept-leaky",
                                 made["stage"], made["condition"], runs.kept_inputs(made))
        planted.append(gate._holds(out, "the kept run against the task of a builder that "
                                   "copies gold into TASK.md", [
                                       problem for problem in binding.task_problems(
                                           made, told, leaky.manifest, bound)
                                       if tasks.TASK_FILE in problem]))
        planted.append(gate._holds(out, "a binding file whose machine hash is edited", [
            problem for problem in binding.problems(
                {**bound, units.MACHINE: "0" * 64}, made, told, task, folder, path)
            if problem.startswith(f"binding: `{units.MACHINE}`")]))
        stale = {**made, "units": {**(made.get("units") or {}), UNIT: "0" * 64}}
        planted.append(_is(out, f"its record with a stale hash of {UNIT}", units.currency(
            root, stale).get(UNIT), units.NOT_CURRENT))
    return passed and all(planted)


def default_pair(root: Path) -> tuple[str, str]:
    """The labels of the pair the gate hashes against (for the report)."""
    return (catalogs.load(catalogs.default_dir(root)).label,
            houses.load(houses.default_dir(root)).label)
