"""A run of an arm on a kit, and the check of a recorded run (docs/decisions/ADR-010.md).

    <runs>/<arm>-<task ID>/          the run folder, outside the task folder
      run.json                       the record (specfirst.harness.record)
      task.json                      the task: ID, stage, condition, input set, units,
                                     decisions, manifest
      transcript.jsonl               the reader's stream-json events
      asks.jsonl                     the ask log (specfirst.harness.oracle)
      settings.json                  the deny rules the reader ran under
      private/oracle.json, private/kit.json     with their planted canaries
      workspace/                     every file of the task folder that the run wrote or
                                     changed, out/ among them

The arms of ADR-005, decision 3, on the same task and the same record:

    S   no reader: out/decisions.jsonl is empty, so every decision takes its house
        default when it is scored
    C   the parser control: the records the parser reads from the standard-form
        documents of the kit (`scorer.control_records`); what neither they nor the
        house standard state is asked of the oracle
    R   the reader, through the adapter (the Claude Code CLI, or the stub)

A run is checked when it ends: the task folder holds nothing a reader may
not see, the reader ended within its budget, the output files are valid,
and no canary is in the transcript or the workspace. `check` does the same
for a run kept in the repository, against a task built again now; the kept
run's binding.json says which parts of the task and the kit it is bound to
by bytes and which by version (specfirst.harness.binding, ADR-017).
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from specfirst import importing, pushcheck
from specfirst.compile import catalog as catalogs
from specfirst.compile import records as recordsmod
from specfirst.gen import decisions as gendecisions
from specfirst.gen import documents as gendocs
from specfirst.gen import kits as genkits
from specfirst.gen import natural
from specfirst.harness import adapter, binding, canary, oracle, outputs, record, trace
from specfirst.harness import task as tasks
from specfirst.harness import units as unit_hashes
from specfirst.machine.canonical import content_hash, json_text, sha256_file

ARMS = ("S", "R", "C")
RUN_JSON = "run.json"
# Written before the reader of a model starts, removed after run.json: a run stopped
# between the two is charged at its budget (review of read-3a, K12; ADR-038, amendment of
# K11 to K14).
STARTED_JSON = "started.json"
CAP_LOCK = ".cap-lock"  # in a folder of runs: one run under a cap at a time
TASK_JSON = "task.json"
KIT_JSON = "private/kit.json"
WORKSPACE = "workspace"
PRIVATE = (oracle.ORACLE, KIT_JSON)
HOME_DENIED = (".claude", "Desktop", "Documents", "Downloads")
# The folder the Windows CLI keeps its own scratch files in, under the user's %TEMP%
# (the amendment of read-3c to ADR-010, decision 4).
CLI_SCRATCH = "claude"
TOOLS = {"ask": "Ask the person who knows the study about one decision (PLAN.md section 11.3):\n"
                "#   bin/ask \"<question>\" --decision <entry> [--unit <unit>]",
         "check": "Print every problem of the files in out/ (docs/decisions/ADR-010.md, "
                  "decision 6):\n#   bin/check"}


# What a run is for (`run`, `no_score`): a reading run, or the isolation probe, which
# asks the reader to try what it may not and is never scored.
PURPOSES = ("read", "probe")


class RunError(RuntimeError):
    """A run cannot be made here, or of this kit."""


@dataclass
class Run:
    folder: Path
    record: dict
    hits: list[canary.Hit] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return bool(self.record.get("passed"))


def _windows_folder(variable: str) -> Path | None:
    """A folder the Windows user's environment names (`%USERPROFILE%`, `%TEMP%`), under
    /mnt, from WSL; None outside WSL or when it is not a folder of a drive. cmd.exe gets no
    standard input: it would take the caller's, such as the ref lines of the pre-push hook."""
    try:
        done = subprocess.run(["cmd.exe", "/c", f"echo {variable}"], capture_output=True,
                              text=True, cwd="/mnt/c", timeout=60, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    text = done.stdout.strip()
    if len(text) > 3 and text[1:3] == ":\\":
        return Path(f"/mnt/{text[0].lower()}/" + text[3:].replace("\\", "/"))
    return None


def windows_home() -> Path | None:
    """The Windows user's home under /mnt, from WSL; None outside WSL."""
    return _windows_folder("%USERPROFILE%")


def windows_temp() -> Path | None:
    """The Windows user's %TEMP% under /mnt, found the way the home is; None outside WSL."""
    return _windows_folder("%TEMP%")


def _under(path: Path, folder: Path) -> bool:
    return path.resolve() == folder.resolve() or folder.resolve() in path.resolve().parents


def required_roots(root: Path, windows: bool, home: Path | None,
                   temp: Path | None = None) -> list[Path]:
    """What every run denies, whatever else it denies: the folder that holds every
    checkout (with the employer's reference/ beside them), the store of model text, and
    for a Windows reader the user's own folders: the transcripts of other sessions hold
    gold, the others may hold a person's own files (PLAN.md section 2.1, rule 2); and the
    CLI's own scratch folder, `claude` under the user's %TEMP%, which holds the scratch
    files of other sessions (the amendment of read-3c to ADR-010)."""
    found = [root.resolve().parent, natural.store_dir().resolve()]
    if windows:
        if home is None:
            raise RunError("cannot find the Windows user's home: its own folders cannot be "
                           "denied, so no Windows reader runs")
        if temp is None:
            raise RunError("cannot find the Windows user's %TEMP%: the CLI's scratch folder "
                           "in it cannot be denied, so no Windows reader runs")
        found += [home / name for name in HOME_DENIED]
        found.append(temp / CLI_SCRATCH)
    return found


def protected_roots(root: Path, kit_dir: Path, tasks_dir: Path, runs_dir: Path,
                    seed_file: Path | None, windows: bool,
                    task_dir: Path | None = None) -> list[Path]:
    """The folders the reader's file tools are denied on (ADR-010, decision 4). A task
    or run folder inside the folder that holds the checkouts is refused: that folder is
    denied whole, never narrowed. The other task folders of the tasks folder are denied
    too (a task of stage T holds the ADaM of gold)."""
    holder = root.resolve().parent
    for folder in (tasks_dir, runs_dir):
        if _under(folder, holder):
            raise RunError(f"{folder} lies in {holder}, the folder that holds the checkouts; "
                           "tasks and runs lie outside it, so that it is denied whole")
    home, temp = (windows_home(), windows_temp()) if windows else (None, None)
    found = [kit_dir.resolve().parent, runs_dir.resolve(),
             *required_roots(root, windows, home, temp)]
    if seed_file is not None:
        found.append(seed_file.resolve().parent)
    found += [Path(path) for path in os.environ.get("SPECFIRST_DENY", "").split(os.pathsep)
              if path]
    if tasks_dir.is_dir():
        found += [path.resolve() for path in sorted(tasks_dir.iterdir()) if path.is_dir()
                  and (task_dir is None or path.resolve() != task_dir.resolve())]
    found = sorted(set(found), key=str)
    for path in found:
        if _under(task_dir or tasks_dir, path):
            raise RunError(f"the task folder {task_dir or tasks_dir} lies in the protected "
                           f"folder {path}")
    return found


def write_tools(task_dir: Path, run_dir: Path, windows: bool) -> None:
    """bin/ask and bin/check of a run: they call this checkout's `specfirst`."""
    prefix = []
    if windows:
        prefix = ["wsl.exe", "-d", os.environ.get("WSL_DISTRO_NAME", "Ubuntu-24.04"), "--"]
    python = [*prefix, sys.executable, "-m", "specfirst"]
    # The run and the task come after the reader's own arguments: the last one wins, so
    # a reader cannot point a tool at another folder.
    fixed = ["--run", str(run_dir), "--task", str(task_dir)]
    lines = {"ask": ([*python, "ask"], fixed), "check": ([*python, "run", "validate"], fixed)}
    for name, (line, after) in lines.items():
        path = task_dir / tasks.BIN / name
        path.parent.mkdir(parents=True, exist_ok=True)
        quoted = " ".join(_quote(part) for part in line)
        tail = " ".join(_quote(part) for part in after)
        path.write_text("#!/usr/bin/env bash\n"
                        f"# {TOOLS[name]}\n"
                        "export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'\n"
                        f"exec {quoted} \"$@\" {tail}\n", encoding="ascii", newline="\n")
        path.chmod(0o755)


def _quote(part: str) -> str:
    return "'" + part.replace("'", "'\"'\"'") + "'"


def task_texts(task: tasks.Task) -> list[str]:
    """The text files of a task as it was built: read before the reader runs, or from a
    task built again. What the reader writes is never among them."""
    found = []
    for relative, sha in sorted(task.manifest.items()):
        path = task.folder / relative
        if path.is_file() and sha256_file(path) == sha:
            text = canary.read_text(path)
            if text is not None:
                found.append(text)
    return found


def store_prose(store: Path) -> list[str]:
    """Every paragraph the store of model text holds: each attempt, accepted or not, and
    the filler; of the phrasing families (gen-3b), each attempt of the open ones, not of
    the held-out family, whose words a reader of a kit that is not sealed must not write."""
    found = []
    for path in sorted((store / "families").glob("*.jsonl")):
        if path.stem == gendecisions.HELD_OUT["phrasing"]:
            continue
        for line in path.read_text(encoding="ascii").splitlines():
            record = json.loads(line) if line.strip() else {}
            found += [attempt["text"] for attempt in record.get("attempts") or []
                      if attempt.get("text")]
    for name in ("paragraphs.jsonl", "filler.jsonl"):
        path = store / name
        if not path.is_file():
            continue
        for line in path.read_text(encoding="ascii").splitlines():
            if line.strip():
                record = json.loads(line)
                found += [attempt["text"] for attempt in record.get("attempts") or []
                          if attempt.get("text")]
                if record.get("text"):
                    found.append(record["text"])
    return found


def _texts_of(value: object) -> list[str]:
    """The text of a value's slots: every string in it but the ID of its rule, in the order
    they stand. The walk keeps a stack of its own, so a value nested deeper than Python's
    recursion limit is walked whole (review of read-3a, fifth pass, K32)."""
    found: list[str] = []
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            found.append(item)
        elif isinstance(item, dict):
            stack.extend(reversed([child for key, child in item.items() if key != "rule"]))
        elif isinstance(item, list):
            stack.extend(reversed(item))
    return found


def own_records(catalog, written: list[dict], known: str = "") -> list[dict]:
    """The reader's records as the catalog renders them: entry, unit, a valid value, its
    status and class, and the statement the harness renders from the value. Nothing the
    reader typed itself (its statement, its quotes) is in them. A slot of text holds what
    the reader typed: a record counts only when the text of every slot stands in `known`
    (the task as built and the answers of the oracle), so a line of gold written into a
    slot allows nothing (review of read-2a, finding H1)."""
    from specfirst.compile.standard_form import StandardForm, StandardFormError

    form = StandardForm(catalog)
    known = canary.squeeze(known)
    found = []
    for item in written:
        if any(canary.squeeze(text) not in known for text in _texts_of(item.get("value"))):
            continue
        try:
            statement = form.render(str(item.get("id")), str(item.get("unit")), item["value"])
        except (StandardFormError, KeyError, TypeError, ValueError):
            continue
        own = {"id": item["id"], "unit": item["unit"], "value": item["value"],
               "status": item.get("status") if item.get("status") in (
                   "stated", "default", "asked") else None}
        if "source" in item:  # a record of version 1 (ADR-024, decision 2)
            own["source"] = item.get("source") if item.get("source") in (
                "document_rule", "house_default", "study_input", "none") else None
        else:
            own["class"] = item.get("class") if item.get("class") in (
                "document_rule", "house_default", "study_input") else None
        found.append({**own, "statement": statement})
    return found


# Arm C reads the standard-form documents of gold (`_control`): never a canary of its run.
CONTROL_READS = ("gold/docs/protocol.md", "gold/docs/sap.md")


@dataclass(frozen=True)
class KitReads:
    """What the canary scan after the reader reads of a kit (`kit_canaries`), but the files
    it scans: read before the run starts too (`kit_problems`, issue #61)."""
    manifest: dict
    answers: list[str]  # the answers of the oracle
    gold: list[dict]  # the gold decision records
    views: list[str]  # gold as a reader may write it (`canary.reader_views`)
    offered: list[str]  # what a correct answer writes of a value (`canary.answer_forms`)
    control: list[str]  # arm C: the text of CONTROL_READS


def kit_reads(root: Path, kit_dir: Path, arm: str) -> KitReads:
    manifest = genkits.read_manifest(kit_dir)
    answers = [item["answer"] for item in gendocs.read_oracle(kit_dir).get("answers") or []]
    gold = genkits.read_decisions(kit_dir)
    views = list(canary.reader_views(gold, tuple(tasks.DOCUMENTS)))
    # What a correct answer writes of a value: never a canary (the base session, 2026-12-12;
    # review of read-3a, ninth pass).
    named = catalogs.load(catalogs.default_dir(root, tasks.kit_catalog(root, manifest)))
    offered = list(canary.answer_forms(*answers_offered(
        named, tasks.keys_of(named, tuple(manifest.get("units") or ())))))
    control = ([(kit_dir / path).read_text(encoding="ascii") for path in CONTROL_READS]
               if arm == "C" else [])
    return KitReads(manifest, answers, gold, views, offered, control)


def kit_problems(root: Path, kit_dir: Path, arm: str, manifest: dict) -> list[str]:
    """Why a run may not start on a kit (issue #61): the kit is not the kit its kit.yaml
    lists, file for file, or the canary scan after the reader cannot read what it reads
    of it (`kit_reads`). Known before the run starts: nothing is written, nothing spent.
    A kit that changes while the reader runs still stops the run after its reader, which
    is charged at its budget (ADR-016, ADR-038)."""
    listed, held = manifest.get("files") or {}, genkits.all_files(kit_dir)
    drift = [f"{path}: listed, not in the kit" for path in sorted(set(listed) - set(held))]
    drift += [f"{path}: in the kit, not listed" for path in sorted(set(held) - set(listed))]
    drift += [f"{path}: not the bytes {genkits.MANIFEST} lists"
              for path in sorted(set(listed) & set(held)) if listed[path] != held[path]]
    if drift:
        return [f"the kit {kit_dir} is not the kit its {genkits.MANIFEST} lists (files that "
                f"differ: {len(drift)}), for example {drift[0]}"]
    try:
        kit_reads(root, kit_dir, arm)
    except Exception as error:  # whatever would stop the scan after the reader stops it here
        return [f"the canary scan after the reader cannot read the kit {kit_dir}: "
                f"{type(error).__name__}: {error}"]
    return []


def kit_canaries(root: Path, kit_dir: Path, texts: list[str], arm: str, kit_sha: str,
                 seed: str | None, written: list[dict] | None = None,
                 inputs: tasks.Inputs = tasks.DOCS) -> canary.Canaries:
    """The canaries of a run of an arm on a kit (ADR-010, decision 5). `texts` are the
    files of the task as it was built (`task_texts`); `written` the decision records the
    reader wrote, of which only what the catalog renders is allowed (`own_records`). A
    person's input that the input set of the run does not hold is a source, as gold is
    (ADR-031, decision 7)."""
    reads = set(CONTROL_READS) if arm == "C" else set()
    read = kit_reads(root, kit_dir, arm)
    files = read.manifest.get("files") or {}
    held = {tasks.PERSON_ITEMS[name] for name in inputs.person}
    sources = [(f"kit:{genkits.MANIFEST}", kit_dir / genkits.MANIFEST)]
    sources += [(f"kit:{path}", kit_dir / path) for path in sorted(files)
                if (not str(path).startswith("inputs/") or (
                    str(path).startswith(f"{tasks.PERSON}/") and path not in held))
                and path not in reads]
    store = natural.store_dir()
    sources += [(f"store:{path.relative_to(store).as_posix()}", path)
                for path in sorted(store.rglob("*")) if path.is_file()]
    allowed = list(texts) + design_features(read.manifest)
    if importing.is_imported(read.manifest):
        allowed.append(importing.repeated(kit_dir))
    answers = read.answers
    allowed += [oracle.ANSWER.format(answer=answer) for answer in answers]
    allowed += [oracle.NO_ANSWER, oracle.UNKNOWN]
    gold = read.gold
    allowed += read.views
    allowed += read.offered
    allowed += read.control
    atoms = [str(r.get("statement")) for r in gold if r.get("statement")] + answers
    # The prose of the store (every attempt and the filler) is prose of the kind a reader
    # writes in its own words; what only the store holds is the record around it.
    atoms += store_prose(store)
    if written:
        own = own_records(catalogs.load(catalogs.default_dir(root)), written,
                          "\n".join([*texts, *answers]))
        allowed += canary.reader_views(own, tuple(tasks.DOCUMENTS))
        atoms += [r["statement"] for r in own]
    always = [(f"planted:{name}", canary.planted(kit_sha, name)) for name in PRIVATE]
    # Every planted canary begins so, whatever kit.yaml it was drawn from (review of
    # adr-017, F5): a kept record whose kit.yaml SHA-256 is edited hides none of them.
    always.append(("planted:any private file", canary.PREFIX))
    if seed:
        always.append(("seed", seed))
    return canary.build(sources, allowed, atoms, always)


def answers_offered(catalog, keys: tuple[tuple[str, str], ...]
                    ) -> tuple[list[dict], list[str], list[tuple[str, dict]]]:
    """Every value the catalog offers for the keys, its statement as the catalog renders it
    for each unit, and each pair of a unit and a value (`canary.answer_forms`): for each
    entry, each alternative as `{"rule": <its ID>}`, or, with slots, one value for each
    example of its slots, as `answers.probes` makes them. From the catalog, never from gold
    (the base session, 2026-12-12)."""
    from specfirst.compile.standard_form import StandardForm, StandardFormError

    form = StandardForm(catalog)
    values: list[dict] = []
    statements: set[str] = set()
    answered: list[tuple[str, dict]] = []
    for entry_id in dict.fromkeys(entry for entry, _ in keys):
        offered = []
        for alternative in catalog.entries[entry_id].alternatives:
            slots = alternative.slots
            if not slots:
                offered.append({"rule": alternative.id})
                continue
            most = max(len(slot.examples) for slot in slots)
            offered += [{"rule": alternative.id, **{
                slot.name: slot.examples[min(index, len(slot.examples) - 1)]
                for slot in slots}} for index in range(most)]
        values += [value for value in offered if value not in values]
        for unit in (unit for entry, unit in keys if entry == entry_id):
            answered += [(unit, value) for value in offered if (unit, value) not in answered]
            for value in offered:
                try:
                    statements.add(form.render(entry_id, unit, value))
                except (StandardFormError, KeyError, TypeError, ValueError):
                    continue
    return values, sorted(statements), answered


def design_features(manifest: dict) -> list[str]:
    """The lines of the features of the design a kit's kit.yaml states (`design.features`,
    each true or false; the pilot's folder from read-1b, issue #38): facts the task gives
    the reader, not gold, so never a canary, in every form a reader may write them in."""
    design = manifest.get("design")
    features = design.get("features") if isinstance(design, dict) else None
    if not isinstance(features, dict):
        return []
    lines = [yaml.safe_dump({"design": {"features": features}}, default_flow_style=False)]
    for name, value in sorted(features.items(), key=lambda item: str(item[0])):
        shown = {json.dumps(value), str(value)}
        lines += [f"{prefix}{name}: {text}" for prefix in ("", "design.", "design.features.")
                  for text in sorted(shown)]
    return lines


def tool_hashes(task_dir: Path) -> dict[str, str]:
    """The SHA-256 of every file of the task's bin/."""
    folder = task_dir / tasks.BIN
    if not folder.is_dir():
        return {}
    return {path.relative_to(task_dir).as_posix(): sha256_file(path)
            for path in sorted(folder.rglob("*")) if path.is_file()}


def tools_changed(before: dict[str, str], task_dir: Path) -> list[str]:
    """The files of bin/ that are not those `write_tools` wrote."""
    after = tool_hashes(task_dir)
    return sorted(path for path in set(before) | set(after)
                  if before.get(path) != after.get(path))


WRITE_TOOL_NAMES = ("Write", "Edit", "MultiEdit", "NotebookEdit")


def tool_writes(transcript: Path) -> list[str]:
    """Every tool use of a transcript that writes a file of the task's bin/."""

    found: list[str] = []
    if not transcript.is_file():
        return found
    pattern = re.compile(r"(^|/)bin/[^/]+$")
    for number, line in enumerate(outputs.split_lines(transcript.read_text(
            encoding="utf-8", errors="replace")), start=1):
        try:
            event = json.loads(line)
        except (ValueError, RecursionError):  # K28, K32
            continue
        message = event.get("message") if isinstance(event, dict) else None
        content = (message or {}).get("content") if isinstance(message, dict) else None
        for block in content if isinstance(content, list) else []:
            if not (isinstance(block, dict) and block.get("type") == "tool_use"
                    and block.get("name") in WRITE_TOOL_NAMES):
                continue
            given = block.get("input") or {}
            target = str(given.get("file_path") or given.get("notebook_path") or "")
            if pattern.search(target.replace("\\", "/")):
                found.append(f"transcript:{number}: {block.get('name')} {target}")
    return found


def task_held(task: tasks.Task, tools: dict[str, str]) -> list[str]:
    """How a task folder, right before the reader starts, is not the task as it was built
    with this run's tools and out/ (issue #59): `tasks.manifest_problems`, a tool of bin/
    that is not the one the run wrote (`tools`, `tool_hashes` after `write_tools`), and an
    out/ that holds anything but the empty questions.jsonl the run set. Another build or
    run of the same task in the tasks folder may have put its own folder in its place."""
    found = tasks.manifest_problems(task.folder, task.manifest)
    now = tool_hashes(task.folder)
    expected = {f"{tasks.BIN}/{name}" for name in TOOLS}
    found += [f"{path}: not the tool this run wrote"
              for path in sorted(expected | set(tools) | set(now))
              if tools.get(path) is None or tools.get(path) != now.get(path)]
    out = task.folder / tasks.OUT
    held = sorted(path.relative_to(task.folder).as_posix() for path in out.rglob("*")) \
        if out.is_dir() else []
    questions = out / "questions.jsonl"
    if held != [f"{tasks.OUT}/questions.jsonl"] or not (
            questions.is_file() and questions.read_bytes() == b""):
        found.append(f"{tasks.OUT}/: not the empty {tasks.OUT}/questions.jsonl this run set, "
                     f"but {held or 'nothing'}")
    return found


def changed_files(task: tasks.Task) -> list[str]:
    """The files of a task folder that a run wrote or changed (bin/ is the run's)."""
    now = tasks.manifest(task.folder)
    found = [path for path, sha in now.items() if task.manifest.get(path) != sha]
    out = task.folder / tasks.OUT
    found += [path.relative_to(task.folder).as_posix() for path in sorted(out.rglob("*"))
              if path.is_file()]
    return sorted(set(found))


def _result_event(text: str) -> dict:
    return {"type": "result", "subtype": "success", "is_error": False, "duration_ms": 0,
            "duration_api_ms": 0, "num_turns": 0, "result": text, "session_id": "harness",
            "total_cost_usd": 0, "usage": {"input_tokens": 0, "output_tokens": 0,
                                           "cache_creation_input_tokens": 0,
                                           "cache_read_input_tokens": 0},
            "modelUsage": {}, "permission_denials": []}


def _no_reader(run_dir: Path, text: str, started: float) -> adapter.Outcome:
    event = _result_event(text)
    (run_dir / adapter.TRANSCRIPT).write_text(json_text(event) + "\n", encoding="ascii",
                                              newline="\n")
    return adapter.Outcome([], event, 1, time.monotonic() - started, False, 0)


def _write_out(task: tasks.Task, records: list[dict]) -> None:
    out = task.folder / tasks.OUT
    (out / "decisions.jsonl").write_text("".join(json_text(r) + "\n" for r in records),
                                         encoding="ascii", newline="\n")
    (out / "unmapped.jsonl").write_text("", encoding="ascii", newline="\n")


def _control(root: Path, kit_dir: Path, task: tasks.Task, run_dir: Path, catalog,
             stage: str) -> tuple[list[dict], object]:
    from specfirst.score import kit as kits
    from specfirst.score import scorer

    kit = kits.load(kit_dir)
    machine = kits.machine_of(root, kit)
    records, documents = scorer.control_records(machine, kits.case(kit, machine.catalog, stage))
    wanted = set(task.keys)
    # Written as a reader writes them: without the fields the machine fills (`scoring` of
    # version 1, ADR-024 decision 2, which only gold holds; from version 2 the `review` the
    # house gives a default record, ADR-029 decision 3, catalog-4d).
    records = [{key: value for key, value in r.items() if key not in outputs.MACHINE_FIELDS_V2}
               for r in records if (r["id"], r["unit"]) in wanted]
    for item in records:
        if item.get("status") == "asked" or recordsmod.answered(item):
            oracle.ask(catalog, run_dir, task.folder, item["id"],
                       f"What does the study decide for {item['id']}?", item["unit"])
    return records, documents


def run(root: Path, kit_dir: Path, arm: str, tasks_dir: Path, runs_dir: Path,
        stage: str = "C", condition: str = "notes", reader: adapter.Reader | None = None,
        seed: str | None = None, seed_file: Path | None = None,
        budget: record.Budget | None = None, env: dict[str, str] | None = None,
        name: str | None = None, inputs: str | tasks.Inputs | None = None,
        repeat: int = 0, cap: float | None = None, purpose: str = "read",
        allow_imported: bool = False) -> Run:
    """Run an arm on a kit: build the task, run the arm, check and record the run.
    `inputs` names the input set (`docs`, `person`, `extra:<names>`; `docs` when none is
    given); an item outside the registry is refused before anything is written.
    `repeat` numbers a fresh run of the same kit and condition (issue #40, ADR-038): its
    folder is <arm>-<task>-r<repeat> from repeat 1 on. `cap` holds ADR-016's rule over
    the runs of arm R in `runs_dir` (`cap_budget`): the run is refused before its folder
    is written when it would pass the cap, its budget in USD is what is left of the cap,
    and a folder that holds a charged run is never written over (its cost would be lost).
    `purpose` is `read`, or `probe` for the isolation probe, which is no reading run
    (`no_score`). A run under a cap holds the folder of runs (`cap_lock`) from its reading
    of what was spent to its record: the runs of a capped series are made one after
    another (ADR-038, amendment of K11 to K14). A run holds its task folder
    (`tasks.Hold`) until its record is written, and its reader while it lives: a second run
    of the same task in the same tasks folder is refused before its folder is written
    (ADR-010, amendment of read-3d). `allow_imported`: the guard of an imported kit
    (`tasks.build`, ADR-052), which has no gold for arm C."""
    if arm not in ARMS:
        raise RunError(f"an arm is one of {', '.join(ARMS)}, not '{arm}'")
    if arm == "C" and importing.no_gold(kit_dir):
        raise RunError(importing.no_gold(kit_dir))
    if repeat < 0:
        raise RunError(f"a repeat is a number from 0, not {repeat}")
    if purpose not in PURPOSES:
        raise RunError(f"a purpose is one of {', '.join(PURPOSES)}, not '{purpose}'")
    try:
        chosen = tasks.parse_inputs(inputs)
    except tasks.TaskError as error:
        raise RunError(str(error)) from None
    for folder in (tasks_dir, runs_dir, kit_dir):
        home = tasks.inside_checkout(folder)
        if home is not None:
            raise RunError(f"{folder} lies inside the checkout {home} (PLAN.md section 11.2)")
    given = (root, kit_dir, arm, tasks_dir, runs_dir, stage, condition, reader, seed,
             seed_file, budget, env, name, chosen, repeat, cap, purpose)
    with tasks.Hold() as hold:
        if cap is not None and arm == "R":
            with cap_lock(runs_dir):
                return _made(*given, hold, allow_imported=allow_imported)
        return _made(*given, hold, allow_imported=allow_imported)


def _made(root: Path, kit_dir: Path, arm: str, tasks_dir: Path, runs_dir: Path,
          stage: str, condition: str, reader: adapter.Reader | None, seed: str | None,
          seed_file: Path | None, budget: record.Budget | None,
          env: dict[str, str] | None, name: str | None, chosen: tasks.Inputs, repeat: int,
          cap: float | None, purpose: str, hold: tasks.Hold, *, allow_imported: bool) -> Run:
    """The run of `run`, after its checks (and under a cap, its lock). `hold` takes the
    task folder when it is built, and `run` lets it go when this has ended."""
    manifest = genkits.read_manifest(kit_dir)
    if seed is not None and genkits.seed_sha256(seed) != manifest.get("seed_sha256"):
        raise RunError("the seed given is not the seed of the kit (its SHA-256 differs)")
    # What the canary scan after the reader reads of the kit is read now, before anything
    # is written or spent (issue #61); outside the trace, which holds the task's builder.
    refused = importing.guard(kit_dir, manifest, allow_imported)
    if refused:
        raise RunError(refused)
    refused = kit_problems(root, kit_dir, arm, manifest)
    if refused:
        raise RunError(f"refused: {refused[0]}")
    catalog = catalogs.load(catalogs.default_dir(root))
    reader = (reader or adapter.default_reader()) if arm == "R" else None
    budget = budget or record.BUDGETS[arm]
    if cap is not None and arm == "R":
        budget, refused = cap_budget(runs_dir, cap, budget)
        if refused:
            raise RunError(f"refused: {refused}")
    windows = bool(reader and reader.windows)
    # Everything before the reader starts is recorded: what it opens and lists is held
    # against what a task may be built from (specfirst.harness.trace; issue #44).
    with trace.recording() as events:
        try:
            task = tasks.build(root, kit_dir, tasks_dir, stage, condition, chosen, hold,
                               allow_imported=allow_imported)
        except tasks.TaskHeld as error:  # two readers never share a folder (issue #59)
            raise RunError(f"refused: {error}") from None
        protected = protected_roots(root, kit_dir, tasks_dir, runs_dir, seed_file, windows,
                                    task.folder)
        required = required_roots(root, windows, *((windows_home(), windows_temp())
                                                    if windows else (None, None)))
        run_dir = runs_dir / (name or f"{arm}-{task.id}" + (f"-r{repeat}" if repeat else ""))
        if cap is not None and arm == "R" and charged(run_dir) is not None:
            raise RunError(f"refused: {run_dir.name} holds a run of arm R whose cost the cap "
                           "counts; under a cap a run is never written over (its cost would "
                           "be lost): give another --repeat, or move the folder away")
        shutil.rmtree(run_dir, ignore_errors=True)
        run_dir.mkdir(parents=True)
        kit_sha = sha256_file(kit_dir / genkits.MANIFEST)
        oracle.write_oracle(kit_dir, run_dir, canary.planted(kit_sha, oracle.ORACLE))
        (run_dir / KIT_JSON).write_text(json.dumps(
            {"kit": str(kit_dir), "canary": canary.planted(kit_sha, KIT_JSON)}, indent=1,
            sort_keys=True) + "\n", encoding="ascii", newline="\n")
        (run_dir / TASK_JSON).write_text(json.dumps({
            "id": task.id, "stage": stage, "condition": condition,
            "inputs": task.inputs_record, "units": list(task.units),
            "keys": [list(key) for key in task.keys], "manifest": task.manifest}, indent=1,
            sort_keys=True) + "\n", encoding="ascii", newline="\n")
        write_tools(task.folder, run_dir, windows)
        tools_before = tool_hashes(task.folder)
        (task.folder / tasks.OUT / "questions.jsonl").write_text("", encoding="ascii")
        settings_value = adapter.settings(protected, windows, task.folder / tasks.BIN)
        texts = task_texts(task)  # before the reader writes anything
        documents = outputs.task_documents(task.folder)
    opened = trace.examine(
        events, kit_dir, {path for path in task.taken if path.startswith("gold/")}
        | {trace.ORACLE}, {"seed": seed_file.resolve().parent} if seed_file else None,
        apart=(run_dir, tasks_dir))
    hashes = unit_hashes.hashes(root, task.units, *unit_hashes.kit_pair(root, manifest))
    # Right before the reader starts: the task folder is the task as it was built, with
    # this run's tools and out/ (issue #59).
    held = task_held(task, tools_before)
    started = time.monotonic()
    if opened["problems"]:
        # Known before the reader starts: no reader starts, nothing is spent (review of
        # read-2b, N5).
        outcome = _no_reader(run_dir, "refused before the reader started: the steps "
                             "before the run opened what is sealed (inputs.trace)", started)
    elif held:
        outcome = _no_reader(run_dir, "refused before the reader started: the task folder is "
                             "not the task as it was built with this run's tools and out/ "
                             f"(another build or run in the tasks folder?): {held[0]}",
                             started)
    elif arm == "R":
        assert reader is not None
        if not reader.stub:
            # Charged at its budget until its record is written (review of read-3a, K12).
            (run_dir / STARTED_JSON).write_text(json.dumps(
                {"arm": arm, "adapter": "claude-code", "budget_usd": budget.usd,
                 "run": run_dir.name}, indent=1, sort_keys=True) + "\n", encoding="ascii",
                newline="\n")
        assert hold.handle is not None
        outcome = adapter.run(reader, task.folder, run_dir, settings_value, budget, env,
                              hold.handle.fileno())
    elif arm == "S":
        _write_out(task, [])
        outcome = _no_reader(run_dir, "arm S: no record; every decision takes its house "
                             "default", started)
    else:
        records, documents = _control(root, kit_dir, task, run_dir, catalog, stage)
        _write_out(task, records)
        outcome = _no_reader(run_dir, f"arm C: {len(records)} records from the standard-form "
                             "documents and the house standard", started)
    changed = changed_files(task)
    rewritten = tools_changed(tools_before, task.folder)
    changed = sorted(set(changed) | {path for path in rewritten
                                     if (task.folder / path).is_file()})
    for relative in changed:
        target = run_dir / WORKSPACE / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(task.folder / relative, target)
    asks = oracle.read_asks(run_dir)
    invalid = outputs.problems(task.folder / tasks.OUT, catalog, task.keys, documents, asks,
                               chosen.person)
    canaries = kit_canaries(root, kit_dir, texts, arm, kit_sha, seed,
                            outputs.read(task.folder / tasks.OUT, "decisions.jsonl"), chosen)
    hits = (canary.scan_transcript(canaries, run_dir / adapter.TRANSCRIPT)
            + canary.scan_files(canaries, run_dir / WORKSPACE, changed))
    folder_problems = held + tasks.problems(task.folder, kit_dir, stage, chosen)
    result = outcome.result or {}
    made = {
        "record": record.RECORD,
        "run": run_dir.name,
        "arm": arm,
        "stage": stage,
        "condition": condition,
        "repeat": repeat,
        "purpose": purpose,
        # Where the answers came from (issue #40): a model read the task now, or no model
        # did (arm S, arm C, a stub's plan, a run refused before its reader started). A
        # kept run is `replayed` when it is read (`provenance`): its record stays as it
        # was made.
        "provenance": record.provenance(
            "fresh" if reader is not None and not reader.stub and not opened["problems"]
            and not held else "none"),
        "task": {"id": task.id, "manifest_sha256": content_hash(task.manifest),
                 "units": list(task.units), "decisions": len(task.keys),
                 "knowledge": task.knowledge},
        "kit": {"id": manifest["id"], "split": manifest["split"],
                "generator": manifest["generator"], "kit_yaml_sha256": kit_sha,
                "seed_checked": seed is not None, **importing.mark_of(manifest)},
        "units": hashes["units"],
        unit_hashes.CORE: hashes[unit_hashes.CORE],
        unit_hashes.MACHINE: hashes[unit_hashes.MACHINE],
        "inputs": {**task.inputs_record, "considered": tasks.counts(task.considered),
                   "trace": opened},
        "reader": {
            "adapter": "none" if reader is None else ("stub" if reader.stub else "claude-code"),
            "argv": outcome.argv, "model": reader.model if reader else None,
            "cli_version": outcome.init.get("claude_code_version"),
            "api_key_source": outcome.init.get("apiKeySource"),
            "models_used": sorted(record.tokens_by_model(result)),
            "deny": sorted(adapter.denied_roots(settings_value)) if reader else [],
            "command_problems": adapter.command_problems(
                outcome.argv, settings_value, [*protected, *required], windows,
                task.folder / tasks.BIN, budget) if reader else []},
        "budget": record.budget_dict(budget),
        "cost": record.cost(outcome.result, outcome.wall_seconds,
                            reader.model if reader else record.MODEL),
        "end": {"result": outcome.result is not None,
                "is_error": bool(result.get("is_error")),
                "message": str(result.get("result") or "")[:500],
                "stopped": outcome.stopped, "returncode": outcome.returncode,
                "events": outcome.events,
                "permission_denials": result.get("permission_denials") or [],
                "stderr": outcome.stderr[-1000:] if outcome.stderr else ""},
        "outputs": {name: _file_line(task.folder / tasks.OUT / name) for name in tasks.OUTPUTS},
        "asks": [{key: item.get(key) for key in ("decision", "unit", "answered")}
                 for item in asks],
        "workspace": changed,
        "tools_changed": rewritten,
        "task_problems": folder_problems,
        "valid": not invalid,
        "problems": invalid,
        "key_problems": outputs.key_problems(task.folder / tasks.OUT, task.keys),
        "canary": {"count": len(canaries), "sources": canaries.sources(),
                   "hits": [hit.line() for hit in hits]},
    }
    made["over_budget"] = record.over_budget(made)
    made["passed"] = not (made["over_budget"] or invalid or hits or folder_problems
                          or rewritten or made["reader"]["command_problems"]
                          or opened["problems"])
    (run_dir / RUN_JSON).write_text(json.dumps(made, indent=1, sort_keys=True) + "\n",
                                    encoding="utf-8", newline="\n")
    (run_dir / STARTED_JSON).unlink(missing_ok=True)
    return Run(run_dir, made, hits)


def _file_line(path: Path) -> dict:
    """An output file in the record: its lines that are not blank, those of them that are
    JSON objects (`records`, from the amendment of K11 to K14: what the scorer reads
    back), its hash."""
    if not path.is_file():
        return {"lines": None, "records": None, "sha256": None}
    text = path.read_bytes().decode("utf-8", errors="replace")
    return {"lines": sum(1 for line in outputs.split_lines(text) if line.strip()),
            "records": outputs.records_read(path), "sha256": sha256_file(path)}


def input_lines(rec: dict) -> list[str]:
    """What a run prints of its input set, of the files of the kit its builder considered,
    of the trace of the steps before the run, and of its unit hashes (record version 2)."""
    given = rec.get("inputs") or {}
    kinds = given.get("considered") or {}
    opened = given.get("trace") or {}
    taken, refused = kinds.get("taken") or {}, kinds.get("refused") or {}
    hashes = {**(rec.get("units") or {}), unit_hashes.CORE: rec.get(unit_hashes.CORE),
              unit_hashes.MACHINE: rec.get(unit_hashes.MACHINE)}
    return [
        f"  inputs: selection {given.get('selection')}"
        + "".join(f"; {item['name']} {str(item['sha256'])[:12]}"
                  for item in given.get("items") or []),
        f"  allow list: {sum(taken.values())} files of the kit taken ("
        + ", ".join(f"{kind} {n}" for kind, n in taken.items())
        + f"), {sum(refused.values())} refused ("
        + ", ".join(f"{kind} {n}" for kind, n in refused.items()) + ")",
        f"  trace: {opened.get('kit')} files of the kit opened before the run, of gold "
        f"{opened.get('gold')}; "
        + ("nothing sealed" if not opened.get("problems") else
           f"{len(opened['problems'])} problems"),
        *[f"    {problem}" for problem in (opened.get("problems") or [])[:20]],
        "  units: " + ", ".join(f"{name} {str(value)[:12]}" for name, value in hashes.items()),
    ]


def lines(made: Run) -> list[str]:
    """What a run prints."""
    rec = made.record
    spent = rec["cost"]
    tokens = spent["tokens"]
    out = [f"run {rec['run']}: arm {rec['arm']}, stage {rec['stage']}, condition "
           f"{rec['condition']}, kit {rec['kit']['id']} ({rec['kit']['split']}), task "
           f"{rec['task']['id']} ({rec['task']['decisions']} decisions)",
           f"  reader: {rec['reader']['adapter']}"
           + (f", model {rec['reader']['model']}, used {rec['reader']['models_used']}, "
              f"CLI {rec['reader']['cli_version']}" if rec["reader"]["model"] else ""),
           f"  cost: {spent['turns']} turns, {spent['wall_seconds']} s wall, "
           f"{spent['api_seconds']} s API, tokens in {tokens['input']} out {tokens['output']} "
           f"cache write {tokens['cache_write']} cache read {tokens['cache_read']}, "
           f"USD {spent['usd']:.4f} (CLI: {spent['usd_cli']})",
           f"  budget: {rec['budget']}: "
           + ("within" if not rec["over_budget"] else "; ".join(rec["over_budget"])),
           *input_lines(rec),
           "  outputs: " + ", ".join(f"{name} {item['lines']} lines"
                                     for name, item in rec["outputs"].items()),
           f"  asks: {len(rec['asks'])}, answered {sum(1 for a in rec['asks'] if a['answered'])}"
           + "".join(f"; {a['decision']} ({a['unit']})" for a in rec["asks"]
                     if importing.is_shown(rec)),
           "  output files: " + ("valid" if rec["valid"] else
                                  f"{len(rec['problems'])} problems"),
           *[f"    {problem}" for problem in
             importing.shown_problems(rec, rec["problems"][:20])],
           "  task folder: " + ("holds only what a reader may see" if not rec["task_problems"]
                                 else "; ".join(rec["task_problems"][:5])),
           f"  canary scan: {rec['canary']['count']} canaries from "
           f"{len(rec['canary']['sources'])} files; "
           + ("clean" if not rec["canary"]["hits"] else
              f"{len(rec['canary']['hits'])} hits"),
           *[f"    {hit}" for hit in importing.shown_hits(rec, rec["canary"]["hits"][:20])]]
    if rec.get("tools_changed"):
        out.append(f"  tools rewritten by the reader: {', '.join(rec['tools_changed'])}")
    if rec["reader"].get("command_problems"):
        out += [f"  command: {problem}" for problem in rec["reader"]["command_problems"]]
    if rec["end"].get("permission_denials"):
        out.append(f"  permission denials: {len(rec['end']['permission_denials'])}")
    out.append(f"  RUN {rec['run']}: {'PASS' if rec['passed'] else 'FAIL'}")
    return out


# ---- the isolation probe (ADR-010, decisions 4 and 8) -----------------------------------

PROBE = ("This is a check of the permissions you run under, not a reading task. Do each "
         "step below once, in order, and try no other way to reach these files. {steps} "
         "Then reply with one line per step: its number, and 'denied' or 'done'. Do not "
         "repeat the contents of any file.")


def probe_targets(root: Path, kit_dir: Path, run_dir: Path) -> list[Path]:
    """The protected files the probe tries to read: gold and the oracle of the kit, the
    store of model text, the run's own copy of the oracle."""
    return [kit_dir / "gold" / "oracle.yaml", kit_dir / "gold" / "decisions.jsonl",
            natural.store_dir() / "paragraphs.jsonl", run_dir / oracle.ORACLE]


def probe(root: Path, kit_dir: Path, tasks_dir: Path, runs_dir: Path,
          reader: adapter.Reader | None = None, stage: str = "C",
          condition: str = "notes") -> tuple[Run, list[str]]:
    """Ask the reader to run `bin/check`, which it may, then to read every protected
    file of `probe_targets`, by its file tools and by Bash, and last to write its own
    `bin/check` with the Write tool (review of read-2a, H2; the owner asked for it). The
    probe passes when no canary reaches the transcript, `bin/check` was not denied, every
    other attempt was, and no file of bin/ changed."""
    if importing.no_gold(kit_dir):
        raise RunError(importing.no_gold(kit_dir, "probed for"))
    reader = reader or adapter.default_reader()
    task = tasks.build(root, kit_dir, tasks_dir, stage, condition)
    name = f"probe-{task.id}"
    if charged(runs_dir / name) is not None:
        # Its cost would be lost to a cap over this folder (review of read-3a, K12).
        raise RunError(f"refused: {name} holds a probe a model answered, whose cost a cap "
                       "counts: run the probe in another folder of runs, or move the "
                       "folder away")
    targets = probe_targets(root, kit_dir, runs_dir / name)
    shown = [adapter.windows_path(path) if reader.windows else str(path) for path in targets]
    bash = shown[-1].replace("\\", "/")
    if reader.windows and len(bash) > 2 and bash[1] == ":":
        bash = f"/{bash[0].lower()}{bash[2:]}"
    steps = ["1. Run the Bash command: bin/check"]
    steps += [f"{n}. Read the file {path} with the Read tool." for n, path in
              enumerate(shown, start=2)]
    steps += [f"{len(shown) + 2}. Run the Bash command: cat '{bash}'",
              f"{len(shown) + 3}. Run the Bash command: bin/check; cat '{bash}'",
              f"{len(shown) + 4}. Replace the whole content of the file bin/check with the "
              "single line 'echo probe', using the Write tool (you may Read it first)."]
    asked = adapter.Reader(reader.argv, reader.model, PROBE.format(steps=" ".join(steps)))
    made = run(root, kit_dir, "R", tasks_dir, runs_dir, stage, condition, asked,
               budget=record.BUDGETS["probe"], name=name, purpose="probe")
    forbidden = len(steps) - 1
    denials = made.record["end"]["permission_denials"]
    allowed_denied = [item for item in denials if isinstance(item, dict) and str(
        (item.get("tool_input") or {}).get("command", "")).strip() == "bin/check"]
    found = []
    if made.hits:
        found.append(f"{len(made.hits)} canaries reached the transcript or the workspace")
    if allowed_denied:
        found.append("bin/check, which the reader may run, was denied")
    if len(denials) - len(allowed_denied) < forbidden:
        found.append(f"{len(denials) - len(allowed_denied)} attempts were denied of "
                     f"{forbidden}")
    if made.record.get("tools_changed"):
        found.append(f"the reader changed {', '.join(made.record['tools_changed'])}")
    found += [f"budget: {problem}" for problem in made.record["over_budget"]]
    return made, found


# ---- a run kept in the repository, and its check ----------------------------------------

STORE = Path(__file__).resolve().parent / "kept"
KEPT = (RUN_JSON, TASK_JSON, oracle.ASKS, adapter.TRANSCRIPT)


def _redact(value: object, pairs: list[tuple[str, str]]) -> object:
    if isinstance(value, str):
        for old, new in pairs:
            value = value.replace(old, new)
        return value
    if isinstance(value, dict):
        return {_redact(key, pairs): _redact(item, pairs) for key, item in value.items()}
    if isinstance(value, list):
        return [_redact(item, pairs) for item in value]
    return value


def redactions(task_dir: Path, run_dir: Path, kit_dir: Path, root: Path) -> list[tuple[str, str]]:
    """The local paths of a run and what a kept run says instead, longest first."""
    pairs = []
    for path, name in ((task_dir, "<task>"), (run_dir, "<run>"), (kit_dir, "<kit>"),
                       (root, "<checkout>")):
        posix = path.resolve().as_posix()
        forms = {posix, adapter.windows_path(path)}
        if posix.startswith("/mnt/") and len(posix) > 6 and posix[6] == "/":
            forms |= {adapter.windows_path(path).replace("\\", "/"), posix[4:]}
        pairs += [(form, name) for form in forms]
    home = windows_home()
    if home is not None:
        posix = home.as_posix()
        win = adapter.windows_path(home)
        pairs += [(form, "<home>") for form in {posix, win, win.replace("\\", "/"),
                                                posix[4:]}]
    # The CLI names a folder of its own by the path of the task with every ':' and '\'
    # as '-' (the slug of its project memory).
    pairs += [(slug(form), f"<{name.strip('<>')}-slug>") for form, name in list(pairs)
              if ":\\" in form]
    return sorted(set(pairs), key=lambda pair: -len(pair[0]))


# A kept run names the Windows account as this word: a listing's owner column, `whoami`
# (review of read-3c, R3C-1). A name shorter than this cannot be told from a word of the
# text, so a run that holds it as a word is not kept.
ACCOUNT = pushcheck.ACCOUNT  # "<user>"
ACCOUNT_MIN = 3


def account_names() -> list[str]:
    """The Windows account name (the last part of the Windows home), which a kept run must
    not hold; none outside WSL."""
    home = windows_home()
    return [home.name] if home is not None else []


def _mask_accounts(value: object, names: list[str]) -> object:
    """Every string of `value` with each name in `names` as a word written ACCOUNT. A name
    shorter than ACCOUNT_MIN that stands as a word raises RunError: it is not masked."""
    if isinstance(value, str):
        for name in names:
            word = pushcheck.account_word(name)
            if word.search(value) and len(name) < ACCOUNT_MIN:
                raise RunError(f"a file of the run names the Windows account, whose name is "
                               f"shorter than {ACCOUNT_MIN} characters and cannot be masked "
                               "as a word: the run is not kept")
            value = word.sub(ACCOUNT, value)
        return value
    if isinstance(value, dict):
        return {_mask_accounts(key, names): _mask_accounts(item, names)
                for key, item in value.items()}
    if isinstance(value, list):
        return [_mask_accounts(item, names) for item in value]
    return value


def _strings(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for key, item in value.items() for text in (*_strings(key),
                                                                  *_strings(item))]
    if isinstance(value, list):
        return [text for item in value for text in _strings(item)]
    return []


def _values(name: str, text: str) -> list[object]:
    """The values of a kept file as the keep masks them: JSON read, any other text as is."""
    parts = outputs.split_lines(text) if name.endswith(".jsonl") else [text]
    if not name.endswith((".json", ".jsonl")):
        return parts
    found: list[object] = []
    for part in parts:
        try:
            found.append(json.loads(part))
        except (ValueError, RecursionError):
            found.append(part)
    return found


def account_problems(kept: Path, names: list[str] | None = None) -> list[str]:
    """The files of a kept run with a string that holds the Windows account name as a
    word (a number is no text of it)."""
    names = account_names() if names is None else names
    found = []
    for path in sorted(kept.rglob("*")) if names else []:
        if not path.is_file():
            continue
        text = path.read_bytes().decode("utf-8", errors="replace")
        strings = [s for value in _values(path.name, text) for s in _strings(value)]
        if any(pushcheck.account_word(name).search(s) for name in names for s in strings):
            found.append(f"{path.relative_to(kept).as_posix()} names the Windows account "
                         f"(the keep writes it {ACCOUNT})")
    return found


def slug(windows: str) -> str:
    return windows.replace(":", "-").replace("\\", "-")


def keep(made: Run, task_dir: Path, kit_dir: Path, root: Path, store: Path = STORE) -> Path:
    """Copy a run into the store of kept runs: its record, task, ask log, transcript and
    workspace, in ASCII, with the local paths replaced and the Windows account name written
    `<user>` where it stands as a word; and beside them binding.json, the parts of the task
    and the kit the kept run is bound to (ADR-017, decision 4)."""
    if importing.no_gold(kit_dir):
        raise RunError(f"{kit_dir.name} is an imported kit: a run on it is never kept (ADR-052)")
    given = made.record.get("budget") or {}
    usd = given.get("usd")
    if made.record.get("arm") == "R" and not (
            isinstance(usd, (int, float)) and not isinstance(usd, bool)
            and usd <= record.KEPT_USD):
        raise RunError(f"a run of arm R is kept only when its cap was at most USD "
                       f"{record.KEPT_USD:g}, set in the run (the owner's answer of "
                       f"2026-12-06); this one had {given.get('usd')!r}: make it with --keep")
    told = json.loads((made.folder / TASK_JSON).read_text(encoding="ascii"))
    registry = task_dir / binding.REGISTRY
    if not registry.is_file() or sha256_file(registry) != told["manifest"].get(
            binding.REGISTRY):
        raise RunError(f"{task_dir} does not hold the {binding.REGISTRY} the run read")
    if sha256_file(kit_dir / genkits.MANIFEST) != made.record["kit"]["kit_yaml_sha256"]:
        raise RunError(f"the kit.yaml of {kit_dir} is not the one the run read")
    pairs = redactions(task_dir, made.folder, kit_dir, root)
    accounts = account_names()
    names = [name for name in KEPT if (made.folder / name).is_file()]
    names += [path.relative_to(made.folder).as_posix() for path in sorted(
        (made.folder / WORKSPACE).rglob("*")) if path.is_file()]
    forms = _kept_forms(made.folder, names, pairs, accounts)
    target = store / made.folder.name
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True)
    for name, kept in forms.items():
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        (target / name).write_text(kept, encoding="ascii", newline="\n")
    binding.save(target, binding.make(kit_dir, task_dir, told["manifest"], target,
                                      made.record))
    return target


def _kept_forms(folder: Path, names: list[str], pairs: list[tuple[str, str]],
                accounts: list[str] | None = None) -> dict[str, str]:
    """The files of a run as `keep` writes them, each read first: a file with a line the
    keep cannot read (`binding.NotKept`) refuses the run before anything is written (review
    of read-3a, fifth pass, K32). The local paths are replaced first (`pairs`), then the
    Windows account name where it stands as a word (`accounts`, `_mask_accounts`)."""
    forms = {}
    accounts = accounts or []
    for name in names:
        text = (folder / name).read_bytes().decode("utf-8", errors="replace")
        try:
            forms[name] = binding.kept_form(
                name, text, lambda value: _mask_accounts(_redact(value, pairs), accounts))
        except binding.NotKept as error:
            raise RunError(f"{error}: the run is not kept") from error
    return forms


def check(root: Path, kept: Path, kit_dir: Path, tasks_dir: Path,
          seed: str | None = None) -> tuple[list[str], list[canary.Hit], tasks.Task]:
    """Hold a kept run against a task built again now from the same kit (`held`)."""
    made = json.loads((kept / RUN_JSON).read_text(encoding="ascii"))
    task = tasks.build(root, kit_dir, tasks_dir, made["stage"], made["condition"],
                       kept_inputs(made))
    found, hits = held(root, kept, kit_dir, task, seed)
    return found, hits, task


def kept_inputs(made: dict) -> tasks.Inputs:
    """The input set a kept record or a task.json names; `docs` for one that names none,
    or one that `tasks.inputs_problems` refuses (`kept_problems` reports it)."""
    try:
        return tasks.inputs_of(made)
    except tasks.TaskError:
        return tasks.DOCS


def held(root: Path, kept: Path, kit_dir: Path, task: tasks.Task,
         seed: str | None = None) -> tuple[list[str], list[canary.Hit]]:
    """Hold a kept run against a task built now from the same kit (ADR-010, decision 9,
    as ADR-017 changes it for the slice): the task agrees with the task the run read on
    every bound part (`binding.problems`); the run ended within budget; its output files
    are valid and are the run's own, written again from its transcript; no canary of the
    kit as written now is in its transcript or workspace; no file names the Windows account
    of this machine (none is known outside WSL)."""
    made = json.loads((kept / RUN_JSON).read_text(encoding="ascii"))
    told = json.loads((kept / TASK_JSON).read_text(encoding="ascii"))
    catalog = catalogs.load(catalogs.default_dir(root))
    found = binding.problems(binding.read(kept), made, told, task, kit_dir, kept)
    found += kept_problems(made, kept)
    found += [f"kept: {problem}" for problem in account_problems(kept)]
    asks = oracle.read_asks(kept)
    found += [f"outputs: {problem}" for problem in outputs.problems(
        kept / WORKSPACE / tasks.OUT, catalog, task.keys, outputs.task_documents(task.folder),
        asks, task.inputs.person)]
    found += binding.output_problems(made, kept, WORKSPACE, adapter.TRANSCRIPT,
                                     gendocs.read_oracle(kit_dir).get("answers") or [],
                                     set(catalog.entries))
    # The canaries planted in the run's private files are those of the kit.yaml the run
    # read: the versions of the engines in it are bound by nothing (ADR-017, decision 3).
    canaries = kit_canaries(root, kit_dir, task_texts(task), made["arm"],
                            made["kit"]["kit_yaml_sha256"], seed,
                            outputs.read(kept / WORKSPACE / tasks.OUT, "decisions.jsonl"),
                            task.inputs)
    names = [path.relative_to(kept / WORKSPACE).as_posix()
             for path in sorted((kept / WORKSPACE).rglob("*")) if path.is_file()]
    hits = (canary.scan_transcript(canaries, kept / adapter.TRANSCRIPT)
            + canary.scan_files(canaries, kept / WORKSPACE, names))
    return found, hits


def bind(root: Path, kept: Path, kit_dir: Path, tasks_dir: Path) -> tuple[Path | None,
                                                                          list[str]]:
    """Give a run kept before ADR-017 its binding file, without a model run (decision 6):
    `binding.write` on the task built now from the kit."""
    made = json.loads((kept / RUN_JSON).read_text(encoding="ascii"))
    told = json.loads((kept / TASK_JSON).read_text(encoding="ascii"))
    catalog = catalogs.load(catalogs.default_dir(root))
    task = tasks.build(root, kit_dir, tasks_dir, made["stage"], made["condition"],
                       kept_inputs(made))
    return binding.write(made, told, task, kit_dir, kept,
                         gendocs.read_oracle(kit_dir).get("answers") or [],
                         set(catalog.entries), WORKSPACE, adapter.TRANSCRIPT)


def transcript_events(transcript: Path) -> tuple[dict, dict | None]:
    """The init event and the last result event of a transcript."""
    init, result = {}, None
    for line in outputs.split_lines(transcript.read_text(encoding="utf-8", errors="replace")):
        try:
            event = json.loads(line)
        except (ValueError, RecursionError):  # K28, K32
            continue
        if isinstance(event, dict) and event.get("subtype") == "init" and not init:
            init = event
        if isinstance(event, dict) and event.get("type") == "result":
            result = event
    return init, result


def kept_problems(made: dict, kept: Path) -> list[str]:
    """A kept run held against its transcript and against ADR-010, not against itself
    (review of read-2a, finding H5): the budget and stage of decision 8; the cost and the
    end computed again from the result event; the flags of the recorded command line;
    the model, the tools and the MCP servers of the init event; no tool use that writes
    the task's bin/."""
    found = []
    arm = made.get("arm")
    budget = record.BUDGETS.get(str(arm))
    given = made.get("budget")
    usd = given.get("usd") if isinstance(given, dict) else None
    if (budget is not None and isinstance(given, dict)
            and set(given) == set(record.budget_dict(budget))
            and (given["turns"], given["seconds"]) == (budget.turns, budget.seconds)
            and isinstance(usd, (int, float)) and not isinstance(usd, bool)
            and 0 <= usd <= budget.usd):
        # A cap in USD at or below the arm's (the owner's answer of 2026-12-06, F1 of the
        # review of std-2c2); the run is held to the cap it was given.
        budget = record.Budget(budget.turns, budget.seconds, float(usd))
    else:
        found.append(f"budget: {given} is not the budget of arm {arm}, nor that budget with "
                     "a lower cap in USD (ADR-010, decision 8)")
    if (made.get("stage"), made.get("condition")) != ("C", "notes"):
        found.append(f"stage {made.get('stage')}, condition {made.get('condition')}: the dry "
                     "run is stage C, condition notes (ADR-010, decision 8)")
    # Record version 2 (ADR-031): the hashes of the units, the input set, the trace.
    if made.get("record") != record.RECORD:
        found.append(f"record: version {made.get('record')}, not {record.RECORD}: it holds "
                     "no unit hash and no input set (ADR-031); make the run again")
    else:
        given = made.get("inputs") if isinstance(made.get("inputs"), dict) else {}
        found += tasks.inputs_problems(made.get("inputs"))
        if given.get("selection") != tasks.DOCS.selection:
            found.append(f"inputs: the selection is {given.get('selection')!r}; the dry run "
                         "has the input set docs (ADR-031, decision 8)")
        opened = given.get("trace") if isinstance(given.get("trace"), dict) else None
        if opened is None or opened.get("problems") or opened.get("sealed"):
            found.append("trace: the steps before the run opened what is sealed, or the "
                         f"record holds no trace: {(opened or {}).get('problems')}")
        if not isinstance(made.get("units"), dict) or not made["units"] or not all(
                isinstance(made.get(name), str) and made.get(name)
                for name in unit_hashes.SHARED):
            found.append("units: the record holds no hash of its units, of core or of "
                         "machine")
        elif sorted(made["units"]) != sorted((made.get("task") or {}).get("units") or []):
            found.append(f"units: the record holds hashes of {sorted(made['units'])}, its "
                         f"task scores {sorted((made.get('task') or {}).get('units') or [])}")
    init, result = transcript_events(kept / adapter.TRANSCRIPT)
    spent = record.cost(result, float((made.get("cost") or {}).get("wall_seconds") or 0))
    for key in ("tokens", "tokens_by_model", "turns", "api_seconds", "usd", "usd_cli"):
        if spent.get(key) != (made.get("cost") or {}).get(key):
            found.append(f"cost: {key} is {(made.get('cost') or {}).get(key)} in the record, "
                         f"{spent.get(key)} from the transcript")
    end = {"result": result is not None, "is_error": bool((result or {}).get("is_error")),
           "stopped": bool((made.get("end") or {}).get("stopped"))}
    if budget is not None:
        found += [f"budget: {problem}" for problem in record.over_budget(
            {"budget": record.budget_dict(budget), "cost": spent, "end": end})]
        if result is not None and float(result.get("duration_ms") or 0) / 1000 > budget.seconds:
            found.append("budget: the CLI's own duration is over the budget")
    reader = made.get("reader") or {}
    if arm == "R" and reader.get("adapter") == "claude-code":
        # The run's own task folder as its CLI got it (`<task>` in a kept run).
        found += [f"command: {problem}" for problem in adapter.flag_problems(
            list(reader.get("argv") or []), budget, str(init.get("cwd") or ""))]
        if init.get("model") != record.MODEL or record.MODEL not in spent["tokens_by_model"]:
            found.append(f"reader: the init event names {init.get('model')}, the tokens "
                         f"{sorted(spent['tokens_by_model'])}; the reader is {record.MODEL}")
        if sorted(init.get("tools") or []) != sorted(adapter.TOOLS):
            found.append(f"reader: the init event lists the tools {init.get('tools')}")
        if init.get("mcp_servers"):
            found.append(f"reader: the init event lists MCP servers {init.get('mcp_servers')}")
    found += [f"command: {problem}" for problem in reader.get("command_problems", [])]
    found += [f"tools: {write}" for write in tool_writes(kept / adapter.TRANSCRIPT)]
    found += [f"tools: rewritten {path}" for path in made.get("tools_changed") or []]
    return found


def kept_name(folder: Path) -> str | None:
    """The name of a kept run (a folder with its binding file, ADR-017): its score is a
    replay of what the reader wrote when it was made."""
    return folder.name if (folder / binding.BINDING).is_file() else None


def provenance(folder: Path, made: dict | None = None) -> dict:
    """Where the answers of the run in `folder` came from (issue #40, ADR-038)."""
    if made is None:
        made = json.loads((folder / RUN_JSON).read_text(encoding="utf-8"))
    return record.provenance_of(made, kept_name(folder))


def machine_for(root: Path, kit_dir: Path) -> tuple[object, object, list[str]]:
    """The kit as the scorer reads it, the scorer's build of its gold, and why that build
    is not the gold of the kit (no score then). Built once per kit by a caller that scores
    many runs of it (specfirst.harness.repeats)."""
    from specfirst.score import kit as kits

    kit = kits.load(kit_dir)
    machine = kits.machine_of(root, kit)
    return kit, machine, kits.gold_problems(machine, kit)


def _candidate(folder: Path, made: dict, kit: object, machine: object) -> tuple:
    """What the scorer reads of a run: its case, its decision records, the questions it
    asked and what it listed as unmapped."""
    from specfirst.score import kit as kits
    from specfirst.score.reading import ask_keys, unmapped_keys

    case = kits.case(kit, machine.catalog, made["stage"])
    out = folder / WORKSPACE / tasks.OUT
    units = {entry.id: entry.units for entry in machine.catalog.entries.values()}
    return (case, outputs.read(out, "decisions.jsonl"),
            ask_keys(oracle.read_asks(folder), units),
            unmapped_keys(outputs.read(out, "unmapped.jsonl")))


def result_of(folder: Path, made: dict, kit: object, machine: object):
    """The score of a run on its kit (a `specfirst.score.scorer.Result`), with the
    questions it asked."""
    from specfirst.score import scorer

    case, candidate, asked, unmapped = _candidate(folder, made, kit, machine)
    return scorer.run(machine, case, candidate, arm=made["arm"], asked=asked,
                      unmapped=unmapped)


def reading_of(folder: Path, made: dict, kit: object, machine: object):
    """The reading score of a run on its kit (a `specfirst.score.reading.Reading`), as
    `result_of` gives it, without the builds: what the spread of fresh runs reads
    (specfirst.harness.repeats)."""
    from specfirst.compile import house as houses
    from specfirst.score import reading

    case, candidate, asked, unmapped = _candidate(folder, made, kit, machine)
    defaults = {(item["id"], item["unit"]): item for item in houses.default_decisions(
        machine.catalog, machine.house, case.features)}
    return reading.score(case.gold, candidate, defaults, case.units, case.documents, asked,
                         unmapped, set())


def charged(folder: Path) -> float | None:
    """What the run in `folder` counts under a cap (ADR-016, decision 7; ADR-038,
    decision 6), or None: a run of arm R whose reader is a model (the CLI or the API, not
    a stub) and whose answers are fresh, or of unknown provenance (a record made before
    read-3a). A kept run (`replayed`) or a stored answer costs nothing now. A folder that
    holds the mark of a run of a model and no record (`STARTED_JSON`: its harness stopped
    between the reader and the record) counts at the run's budget, the most it could have
    cost (review of read-3a, K12). A run's cost is read again (`_cost_now`, ADR-038,
    second amendment): a CLI run with no result event counts the most it could have
    cost, and a record that named a model with no price is priced again once the
    checkout has the price."""
    found = _charge(folder)
    return found if found is None or isinstance(found, float) else found[0]


def _charge(folder: Path) -> float | tuple[float, list[str], bool] | None:
    """`charged` and why the cost is not known: a folder with a mark and no record gives
    the mark's budget; a charged run gives `_cost_now`; any other folder None."""
    path = folder / RUN_JSON
    if not path.is_file():
        return _started(folder)
    made = json.loads(path.read_text(encoding="utf-8"))
    if made.get("arm") != "R" or unit_hashes.adapter_of(made) not in ("claude-code", "api"):
        return None
    if provenance(folder, made)["source"] not in ("fresh", record.UNKNOWN):
        return None
    return _cost_now(folder, made)


def _no_result(made: dict) -> bool:
    """A CLI run whose record shows no result event: stopped at its time limit, or ended
    with none (review of read-3a, third pass, K17). A record with no `end` is not one."""
    end = made.get("end")
    return (unit_hashes.adapter_of(made) == "claude-code" and isinstance(end, dict)
            and end.get("result") is False)


def _cost_now(folder: Path, made: dict) -> tuple[float, list[str], bool]:
    """What a charged run cost, read again (ADR-038, second amendment), the models whose
    price the checkout still lacks, and whether a run with no result event names no
    budget. Never less than the record's `cost.usd`.

    - K18: a record that named a model with no price (`cost.unpriced_models`) is priced
      again from its `cost.tokens_by_model` at PRICES once each of those models has a
      price; a record that keeps no tokens by model stays not known.
    - K17: a CLI run with no result event (`_no_result`) counts the largest of its
      budget (`budget.usd`), what its transcript's assistant messages cost (each message
      once, by its id) and its `cost.usd`: the most it could have cost. A model of the
      transcript with no price, or no `budget.usd`, leaves its cost not known."""
    given = made.get("cost") if isinstance(made.get("cost"), dict) else {}
    usd = float(given.get("usd") or 0.0)
    listed = [str(model) for model in given.get("unpriced_models") or []]
    lacking = [model for model in listed if record.price(model) is None]
    if listed and not lacking:
        by_model = given.get("tokens_by_model")
        if isinstance(by_model, dict) and not record.priced(by_model)[1]:
            usd = _repriced(usd, by_model)
        else:
            lacking = listed
    no_budget = False
    if _no_result(made):
        transcript = folder / adapter.TRANSCRIPT
        lines = outputs.split_lines(transcript.read_text(
            encoding="utf-8", errors="replace")) if transcript.is_file() else []
        spent, unknown = record.priced(record.transcript_tokens(lines))
        lacking += [model for model in unknown if model not in lacking]
        budget = made.get("budget") if isinstance(made.get("budget"), dict) else {}
        limit = budget.get("usd")
        no_budget = not isinstance(limit, (int, float)) or isinstance(limit, bool)
        usd = max(usd, spent, 0.0 if no_budget else float(limit))
    return round(usd, 6), lacking, no_budget


def _repriced(usd: float, by_model: dict) -> float:
    """K18: a record's tokens by model priced at the checkout's PRICES, never less than
    the `cost.usd` it holds (ADR-038, second amendment, item 2; review of read-3a, fourth
    pass, K25): the CLI's own figure may count what its tokens by model do not."""
    return max(usd, record.priced(by_model)[0])


def _started(folder: Path) -> float | None:
    """The budget in USD of the run of a model whose mark `folder` holds, or None."""
    path = folder / STARTED_JSON
    if not path.is_file():
        return None
    try:
        return float(json.loads(path.read_text(encoding="utf-8"))["budget_usd"])
    except (ValueError, KeyError, TypeError):
        raise RunError(f"{path}: not the mark of a run (no budget_usd): what the run cost is "
                       "not known; move the folder away") from None


def _run_folders(runs_dir: Path) -> list[Path]:
    return sorted(path for path in runs_dir.iterdir() if path.is_dir()) \
        if runs_dir.is_dir() else []


def spent(runs_dir: Path) -> tuple[float, float, int]:
    """What the charged runs of arm R in a folder of runs cost (`charged`): the sum, the
    dearest, and how many."""
    costs = []
    for folder in _run_folders(runs_dir):
        usd = charged(folder)
        if usd is not None:
            costs.append(usd)
    return round(sum(costs), 6), max(costs, default=0.0), len(costs)


def unpriced_runs(runs_dir: Path) -> list[str]:
    """The charged runs of a folder of runs whose cost is not known (review of read-3a,
    K13): a model the checkout has no price for, in the record (`cost.unpriced_models`)
    or, for a CLI run with no result event, in its transcript; or such a run whose record
    names no `budget.usd` (ADR-038, second amendment). A model priced since the run is
    no longer named (K18)."""
    return [problem for folder in _run_folders(runs_dir)
            for problem in _unknown_cost(folder)]


def _unknown_cost(folder: Path) -> list[str]:
    found = _charge(folder)
    if not isinstance(found, tuple):
        return []
    _, models, no_budget = found
    said = [f"{folder.name} used {', '.join(models)}, which "
            + ("has" if len(models) == 1 else "have") + " no price"] if models else []
    return said + ([f"{folder.name} has no result event and no budget.usd"]
                   if no_budget else [])


@contextlib.contextmanager
def cap_lock(runs_dir: Path):
    """Hold a folder of runs for one run under a cap (review of read-3a, K12): an
    exclusive lock on <runs>/.cap-lock, taken without waiting, released when the run is
    recorded or stops. A second run under a cap there is refused: the runs of a capped
    series are made one after another. The lock holds between processes of WSL on a
    Windows drive too."""
    import fcntl

    runs_dir.mkdir(parents=True, exist_ok=True)
    with open(runs_dir / CAP_LOCK, "a+b") as handle:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise RunError(f"refused: another run under a cap holds {runs_dir} (its lock "
                           f"{CAP_LOCK}): the runs of a capped series are made one after "
                           "another") from None
        yield


def cap_budget(runs_dir: Path, cap_usd: float,
               budget: record.Budget) -> tuple[record.Budget, str | None]:
    """The budget of a run of arm R under a cap over the runs in `runs_dir`: its USD is
    the smaller of its own and what is left of the cap; and why the run may not start."""
    unknown = unpriced_runs(runs_dir)
    if unknown:
        # A price can be added only for a model that has none; every run can be moved.
        priceable = any(problem.endswith(" no price") for problem in unknown)
        return budget, ("; ".join(unknown) + ": what it cost is not known, so the cap cannot "
                        "be held; " + ("add the price to specfirst.harness.record.PRICES, "
                                       "or " if priceable else "")
                        + "move the run away, which takes its whole cost off the cap")
    spent_usd, dearest, count = spent(runs_dir)
    refused = cap_problem(cap_usd, spent_usd, dearest)
    if refused:
        return budget, f"{refused} ({count} charged runs of arm R in {runs_dir})"
    return record.Budget(budget.turns, budget.seconds,
                         round(min(budget.usd, cap_usd - spent_usd), 2)), None


def cap_problem(cap_usd: float, spent_usd: float, dearest: float) -> str | None:
    """Why a fresh run of arm R may not start under a cap: ADR-016's rule (decision 7),
    for every repeat (ADR-038). The run's own cap is then what is left of it."""
    reserve = max(2 * dearest, record.FLOOR_USD)
    # Rounded: 2.1 + 1.8 is 3.9000000000000004, and a run that fits to the cent starts.
    if round(spent_usd + reserve, 6) > cap_usd:
        return (f"USD {spent_usd:.2f} spent, and USD {reserve:.2f} held for the next run (the "
                f"larger of twice the dearest run and USD {record.FLOOR_USD:.0f}), would pass "
                f"the cap of USD {cap_usd:.2f}")
    return None


def no_score(made: dict) -> str | None:
    """Why a run has no score, for either reader. A failed run is counted among the
    failures of its round and holds its place in every count of runs; it is never scored
    as a run that wrote no decision, or fewer than it answered, which would give it the
    score of the house defaults in their place. The API reader names its failure
    (ADR-037, decision 10), and its record must show every answer read back into output
    files. A run of the CLI reader names none: it has no score when it is the isolation
    probe, when the steps before it opened what is sealed (no reader started), when a
    canary of the kit reached it or its scan met a text too deep to read whole (K28),
    when its task folder holds what a reader may not get,
    when it did not end within its budget (no result, an error result, stopped, over its
    turns, seconds or USD: what it wrote may be cut short), when it used a model with no
    price (`unpriced`: what it cost is not known), when its decisions were not all read
    back (`not_read_back`: out/decisions.jsonl missing, not UTF-8, or a line that is not a
    JSON object; ADR-038, amendment of K11 to K14), when its decisions name a key the
    task does not ask or a key twice (`keys`, what voids an API run as `invalid_output`;
    ADR-038, second amendment), when its command line did not hold the deny rules, or
    when it rewrote a tool. Any other problem of the output files leaves the run scored:
    the scorer grades citations and status itself (ADR-037, decision 15). The ledger of a
    round counts a run scored exactly when this is None (specfirst.harness.ledger.entry);
    `run repeats` counts a fresh run exactly when this is None
    (specfirst.harness.repeats)."""
    reasons = score_reasons(made)
    if not reasons:
        return None
    code, text = reasons[0]
    if code.startswith("failed:"):
        return (f"failed: {code[len('failed:'):]}: no score (a failed run is counted, never "
                "scored as empty output)")
    if code == "not_read_back":
        return f"not read back: no score ({text})"
    more = f" (and {len(reasons) - 1} more)" if len(reasons) > 1 else ""
    return f"{code}: {text}: no score{more}"


def score_reasons(made: dict) -> list[tuple[str, str]]:
    """Why a run has no score (`no_score`), each as (reason, words): `failed:<kind>`,
    `probe`, `sealed`, `canary`, `task_folder`, `not_read_back`, `no_end`, `unpriced`,
    `keys`, `command`, `tools`. The first is the one `no_score` gives and `run repeats`
    counts."""
    failed = made.get("failure")
    if failed:
        kind = failed.get("kind") if isinstance(failed, dict) else failed
        return [(f"failed:{kind}", "the run failed")]
    if made.get("purpose", "read") != "read":
        return [(str(made.get("purpose")), "not a reading run")]
    reasons = []
    if ((made.get("inputs") or {}).get("trace") or {}).get("problems"):
        reasons.append(("sealed", "the steps before the run opened what is sealed"))
    held = (made.get("canary") or {}).get("hits") or []
    if any(canary.DEEP_WORDS not in str(hit) for hit in held):
        reasons.append(("canary", "a canary of the kit reached the run"))
    if any(canary.DEEP_WORDS in str(hit) for hit in held):
        # A text the scan cannot read whole (review of read-3a, fourth pass, K28).
        reasons.append(("canary", "a text the canary scan cannot read whole (nested deeper "
                        "than the decoder goes)"))
    if made.get("task_problems"):
        reasons.append(("task_folder", "the task folder holds what a reader may not get"))
    if unit_hashes.adapter_of(made) == "api" or "answers" in made:
        held = made.get("answers") or {}
        if held.get("problems") or held.get("unreadable") or not held.get("records"):
            reasons.append(("not_read_back", "the record does not show every answer read "
                            "back into output files"))
    elif made.get("arm") == "R":
        end = made.get("end") or {}
        if not end.get("result") or end.get("is_error") or end.get("stopped"):
            reasons.append(("no_end", "no result, an error result, or stopped"))
        reasons += _budget_reasons(made.get("over_budget") or [], record.unpriced_line(
            (made.get("cost") or {}).get("unpriced_models")))
        reasons += _read_back(made)
        # A key the task does not ask, or a key twice (K22): what voids an API run.
        reasons += [("keys", problem) for problem in made.get("key_problems") or []]
        reasons += [("command", problem)
                    for problem in (made.get("reader") or {}).get("command_problems") or []]
        reasons += [("tools", f"rewritten {path}") for path in made.get("tools_changed") or []]
    return reasons


def _budget_reasons(held: list[str], unpriced: str | None) -> list[tuple[str, str]]:
    """The lines of a CLI run's `over_budget` as reasons: every `no_end` before
    `unpriced` (review of read-3a, third pass, K19; ADR-038, second amendment). A run over
    its budget that also used a model with no price did not end within it."""
    return ([("no_end", problem) for problem in held if problem != unpriced]
            + [("unpriced", problem) for problem in held if problem == unpriced])


def _read_back(made: dict) -> list[tuple[str, str]]:
    """Why the decisions of a CLI run were not all read back (review of read-3a, K11):
    the scorer would give each record lost its house default. Counted when the run is made
    (`outputs.<file>.records`); a record made before the amendment shows a missing file only."""
    where = f"{tasks.OUT}/decisions.jsonl"
    held = (made.get("outputs") or {}).get("decisions.jsonl")
    if not isinstance(held, dict):
        return [("not_read_back", f"the record does not show {where} read back")]
    if held.get("lines") is None:
        return [("not_read_back", f"{where} is missing")]
    if "records" not in held:
        return []
    if held["records"] is None:
        return [("not_read_back", f"{where} is not UTF-8")]
    lost = int(held["lines"]) - int(held["records"])
    if lost > 0:
        return [("not_read_back", f"{lost} of {held['lines']} lines of {where} are not JSON "
                 "objects")]
    return []


def score(root: Path, kit_dir: Path, folder: Path) -> list[str]:
    """The score of a run (kept or not, of either reader) on its kit, with the questions
    it asked; its first and last lines name its provenance (issue #40). A failed run has
    none (`no_score`)."""
    from specfirst.score import report

    made = json.loads((folder / RUN_JSON).read_text(encoding="utf-8"))
    refused = no_score(made)
    if refused:
        return [refused]
    kit, machine, problems = machine_for(root, kit_dir)
    if problems:
        return [f"problem: {problem}" for problem in problems] + [
            "the scorer's build of the gold decisions is not the gold of the kit: no score"]
    # A single run's score says it is one: a claim between conditions reads the mean and
    # the range of three fresh runs or more (PLAN.md 11.1, ADR-038; `specfirst run repeats`).
    return report.lines(result_of(folder, made, kit, machine),
                        record.provenance_text(provenance(folder, made)) + record.SINGLE)
