"""The scrambled-gold proof: gold has no influence on a task (issue #44, item 2;
docs/decisions/ADR-031.md, decision 10).

The canary scan finds gold that a reader was not given (ADR-010, decision
5). It cannot find gold that the task builder itself wrote into the task:
that text is part of the task, and so it counts as allowed. This module
proves the other direction without relying on the reader.

`scramble` writes a copy of a kit whose answer side is scrambled:

    gold/decisions.jsonl    the records permuted and every field changed: each
                            decision gets the value, the statement, the status,
                            the source and the citations of the next one, each
                            changed (`changed`), so that no field keeps its bytes
                            even where two records share it
    gold/oracle.yaml        every field of every answer but the decision it is of
                            changed: the answer, the value
    twin/ and the rest      every other file the stage and the input set do not
    of gold/                take is replaced by a line that names it
    kit.yaml                the hashes of the files as they are now; the keys that
                            describe the answer side (`SCRAMBLED_KEYS`) replaced

What the stage and the input set take by design is left alone: the
documents, the house standard, the visible data, and whatever else
`task.considered` takes (the ADaM of gold at stage T, a named extra).

`same_task` builds the task from the kit and from its scrambled copy: every
file must have the same bytes, so the task has the same ID. A builder that
copies one value of gold into TASK.md gives two tasks that differ in
TASK.md, and the check names the file (`leaky_build` is that builder, the
planted defect of rule R5). `same_outputs` holds the out/ files of two runs
against each other: a reader that acts the same on both tasks writes the
same files.

The answers of the oracle reach a run by design, through `bin/ask`
(PLAN.md section 11.3): a run that asks is told another answer on the
scrambled copy. The proof is about the task and about what the harness
writes, not about what the person who knows the study says.

What stays the same is what the copy must keep to be a kit of the same
study: which decisions there are (`id`, `unit`), how many, and the files
the stage and the input set take. A builder whose output depends on those
alone gives the same task from both, as it should.
"""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable
from pathlib import Path

import yaml

from specfirst.gen import kits as genkits
from specfirst.harness import task as tasks
from specfirst.machine.canonical import sha256_file

MARK = "scrambled"
# The keys of kit.yaml that describe the answer side: the values the scenario gives, the
# probes planted for the decisions, the properties decided on gold, the plan of the
# documents (which decision is stated where).
SCRAMBLED_KEYS = ("decisions", "documents", "probes", "properties")
# What a decision record keeps when the records are permuted: the decision it is of.
KEY_FIELDS = ("id", "unit")
Build = Callable[..., tasks.Task]


class LeakError(RuntimeError):
    """A scrambled copy cannot be written here, or of this kit."""


def changed(value: object) -> object:
    """A value that is not the value given, whatever it is: a text reversed and marked
    (so that one that reads the same both ways changes too), anything else marked."""
    if isinstance(value, str):
        return f"{value[::-1]} ({MARK})"
    return {MARK: value}


def permuted(text: str) -> str:
    """The decision records of a kit with their answers permuted and changed: each record
    keeps its decision (`id`, `unit`) and takes every other field of the next record,
    changed (review of read-2b, H3: two records may share a status or a value)."""
    records = [json.loads(line) for line in text.splitlines() if line.strip()]
    found = []
    for number, record in enumerate(records):
        other = records[(number + 1) % len(records)]
        found.append({**{key: changed(value) for key, value in other.items()
                         if key not in KEY_FIELDS},
                      **{key: record[key] for key in KEY_FIELDS if key in record}})
    return "".join(json.dumps(record, sort_keys=True, ensure_ascii=True) + "\n"
                   for record in found)


ORACLE_KEYS = ("decision", "unit")  # what an answer of the oracle keeps: what it answers


def changed_oracle(text: str) -> str:
    """The oracle file of a kit with every field of every answer changed but the decision
    it answers: the answer text and the value (review of read-2b, H3)."""
    data = yaml.safe_load(text) or {}
    answers = [{key: value if key in ORACLE_KEYS else changed(value)
                for key, value in item.items()} for item in data.get("answers") or []]
    return yaml.safe_dump({**data, "answers": answers}, sort_keys=False,
                          default_flow_style=False, allow_unicode=False, width=10_000)


def replaced(path: str) -> bytes:
    """What stands in for a file the task does not take: a line that names it."""
    return f"{MARK}: {path}\n".encode("ascii")


def scramble(kit_dir: Path, out: Path, stage: str = "C",
             inputs: str | tasks.Inputs | None = None) -> Path:
    """Write the scrambled copy of a kit into `out` (missing or empty) and return it."""
    if out.exists() and any(out.iterdir()):
        raise LeakError(f"{out} is not empty")
    manifest = genkits.read_manifest(kit_dir)
    plan = tasks.considered(manifest.get("files") or {}, stage, tasks.parse_inputs(inputs))
    for item in plan:
        if item.path == genkits.MANIFEST:
            continue
        source, target = kit_dir / item.path, out / item.path
        target.parent.mkdir(parents=True, exist_ok=True)
        if item.target:  # what the stage and the input set take by design
            shutil.copyfile(source, target)
        elif item.kind == "gold_decisions":
            target.write_text(permuted(source.read_text(encoding="ascii")), encoding="ascii",
                              newline="\n")
        elif item.kind == "answers":
            target.write_text(changed_oracle(source.read_text(encoding="ascii")),
                              encoding="ascii", newline="\n")
        else:
            target.write_bytes(replaced(item.path))
    changed = {**manifest, **{key: {MARK: key} for key in SCRAMBLED_KEYS if key in manifest}}
    changed["files"] = genkits.all_files(out)
    genkits.write_manifest(out, changed)
    return out


def scramble_problems(kit_dir: Path, scrambled: Path, stage: str = "C",
                      inputs: str | tasks.Inputs | None = None) -> list[str]:
    """Why a folder is not the scrambled copy of a kit for a stage and an input set: a
    file the task takes that differs, a file it does not take that is the same (but an
    empty file of records, which has nothing to permute), a file that is missing."""
    first = genkits.read_manifest(kit_dir).get("files") or {}
    second = genkits.read_manifest(scrambled).get("files") or {}
    found = []
    for item in tasks.considered(first, stage, tasks.parse_inputs(inputs)):
        if item.path == genkits.MANIFEST:
            continue
        if item.path not in second:
            found.append(f"{item.path}: not in the scrambled copy")
        elif item.target and first[item.path] != second[item.path]:
            found.append(f"{item.path}: the task takes it, and the scrambled copy changes it")
        elif not item.target and first[item.path] == second[item.path] and not _nothing(
                kit_dir / item.path, item.kind):
            found.append(f"{item.path}: the task does not take it, and the scrambled copy "
                         "holds it unchanged")
    found += [f"{path}: only in the scrambled copy" for path in sorted(set(second) - set(first))]
    if sha256_file(kit_dir / genkits.MANIFEST) == sha256_file(scrambled / genkits.MANIFEST):
        found.append(f"{genkits.MANIFEST}: unchanged")
    return found


def _nothing(path: Path, kind: str) -> bool:
    """A file with nothing to scramble: no decision record to permute (a real study has
    no gold decisions), no answer to change."""
    if kind == "gold_decisions":
        return not any(line.strip() for line in path.read_text(encoding="ascii").splitlines())
    if kind == "answers":
        text = path.read_text(encoding="ascii")
        return changed_oracle(text) == text
    return False


def changed_count(kit_dir: Path, scrambled: Path) -> tuple[int, int]:
    """How many files of a kit its scrambled copy changes, and how many it leaves."""
    first = genkits.read_manifest(kit_dir).get("files") or {}
    second = genkits.read_manifest(scrambled).get("files") or {}
    changed = sum(1 for path in first if first[path] != second.get(path))
    return changed, len(first) - changed


def differences(first: dict[str, str], second: dict[str, str]) -> list[str]:
    """The paths at which two manifests differ."""
    return sorted(path for path in set(first) | set(second)
                  if first.get(path) != second.get(path))


def same_task(root: Path, kit_dir: Path, scrambled: Path, tasks_dir: Path, stage: str = "C",
              condition: str = "notes", inputs: str | tasks.Inputs | None = None,
              build: Build = tasks.build) -> list[str]:
    """Why the task built from a kit is not the task built from its scrambled copy: the
    files whose bytes differ. No problem: gold had no influence on the task."""
    one = build(root, kit_dir, tasks_dir / "kit", stage, condition, inputs)
    two = build(root, scrambled, tasks_dir / MARK, stage, condition, inputs)
    found = [f"{path}: the task of the kit and the task of its scrambled copy differ"
             for path in differences(one.manifest, two.manifest)]
    if one.id != two.id and not found:
        found.append(f"the task IDs differ: {one.id}, {two.id}")
    return found


def leaky_build(root: Path, kit_dir: Path, tasks_dir: Path, stage: str = "C",
                condition: str = "notes", inputs: str | tasks.Inputs | None = None) -> tasks.Task:
    """The planted defect of the proof (rule R5): a builder that reads one value of gold
    into TASK.md, as an example. The canary scan allows it, for it is text of the task."""
    made = tasks.build(root, kit_dir, tasks_dir, stage, condition, inputs)
    records = genkits.read_decisions(kit_dir)
    example = str(records[0].get("statement")) if records else "nothing"
    path = made.folder / tasks.TASK_FILE
    path.write_text(path.read_text(encoding="ascii") + f"\nFor example: {example}\n",
                    encoding="ascii", newline="\n")
    found = tasks.manifest(made.folder)
    folder = tasks_dir / tasks.task_id(found)
    shutil.rmtree(folder, ignore_errors=True)
    made.folder.rename(folder)
    return tasks.Task(folder, tasks.task_id(found), made.stage, made.condition, made.units,
                      made.keys, found, made.inputs, made.considered)


def out_files(folder: Path) -> dict[str, str]:
    """The SHA-256 of every file of an out/ folder, by name."""
    return {path.relative_to(folder).as_posix(): sha256_file(path)
            for path in sorted(folder.rglob("*")) if path.is_file()}


def same_outputs(first: Path, second: Path) -> list[str]:
    """Why two out/ folders are not the same files: of the run on a kit and of the run
    of a reader that acts the same on its scrambled copy."""
    one, two = out_files(first), out_files(second)
    if not one:
        return [f"{first}: no output file"]
    return [f"out/{path}: the run on the kit and the run on its scrambled copy differ"
            for path in differences(one, two)]
