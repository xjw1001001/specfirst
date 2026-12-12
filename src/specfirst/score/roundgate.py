"""The checks of `specfirst gate read-1d`: the round record (issue #47;
docs/decisions/ADR-039.md).

A round holds the kits of one split, and a spread needs five: the kits are the four
train kits of the seed of the gate gen-2a (kits 1 to 4) and kit 1 of the seed `read-1d`, a
train kit too, written into a folder outside every checkout. On each: arm S, arm C, and
the stub reader (a reader that reads gold right) on the input sets docs, person and
extra:shells: 25 runs, no model called. Kit 5 of the gate seed, a dev kit, has one run of
arm S, for the plant of a round of two splits.

    content check   the honest record passes; every kind the check refuses is planted, in
                    the record and in a run's record the writer copies a label from, and
                    found; a refused record is not written
    round record    `specfirst round record` on the 25 runs: a line per set of runs that
                    pair, a spread from five kits, the gap to arm C, what the sets person
                    and extra give counted apart; written once; made again, the same
                    bytes (P1); the record of a module
    rounds frozen   every round file of the checkout, and the history of git; planted on a
                    repository of its own: a change, a deletion, a rename, a path added
                    twice with two contents

Each check first shows that it fails on what it is for (rule R5).
"""

from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path

from specfirst.gen import gate2
from specfirst.gen import kits as genkits
from specfirst.harness import adapter, gate, record, runs
from specfirst.harness import task as tasks
from specfirst.harness.canary import PREFIX
from specfirst.machine.canonical import sha256_file
from specfirst.score import roundcheck, rounds

Out = Callable[[str], None]
KITS = 5  # train kits: a spread shows from five
OTHER_SEED = "read-1d"  # its kit 1 is the fifth train kit
DEV = 5  # kit 5 of the gate seed: a dev kit
UNIT = "tfl-ae-summary"
KIT_FORM = "sf4k7mzq"  # of the form of a kit ID (site-1's plant), no kit's
MODULE = "mod-ae-emergence"
SETS = ("docs", "person", "extra:shells")
_STATE: dict[str, object] = {}


def _scratch() -> Path:
    if "scratch" not in _STATE:
        _STATE["scratch"] = Path(tempfile.mkdtemp(prefix="specfirst-read1d-"))
    return _STATE["scratch"]  # type: ignore[return-value]


def cleanup() -> None:
    if "scratch" in _STATE:
        shutil.rmtree(_STATE["scratch"], ignore_errors=True)  # type: ignore[arg-type]
    _STATE.clear()


def _holds(out: Out, name: str, problems: list[str]) -> bool:
    """A planted defect counts when the check finds it."""
    out(f"  planted, {name}: " + (f"found ({problems[0]})" if problems else "NOT FOUND"))
    return bool(problems)


def _kits(root: Path, out: Out) -> list[tuple[Path, str]]:
    """The five train kits with their seeds; the dev kit apart, in kits-dev/."""
    from specfirst.score import gate as scoregate

    kits_dir = _scratch() / "kits"
    if not scoregate.write_kits(root, kits_dir, out, count=DEV):
        raise RuntimeError("the kits of the gate seed could not be written")
    (_scratch() / "kits-dev").mkdir()
    shutil.move(str(kits_dir / f"kit-{DEV:03d}"), str(_scratch() / "kits-dev"))
    seed = genkits.kit_seed(OTHER_SEED, 1)
    genkits.generate_apart(root, seed, kits_dir / "kit-101", genkits.split_of(1), number=1,
                           hash_seed="1", zone=None)
    manifest = genkits.read_manifest(kits_dir / "kit-101")
    out(f"kit 1 of the set of the seed '{OTHER_SEED}': {manifest['id']}, {manifest['split']}")
    return [(kits_dir / f"kit-{number:03d}", genkits.kit_seed(gate2.SEED, number))
            for number in range(1, DEV)] + [(kits_dir / "kit-101", seed)]


def _runs(root: Path, out: Out) -> tuple[Path, Path]:
    """The kits and the 25 runs of the gate, and the run on the dev kit, made once per
    process."""
    if "runs" in _STATE:
        return _STATE["kits"], _STATE["runs"]  # type: ignore[return-value]
    kits_dir, runs_dir = _scratch() / "kits", _scratch() / "runs"
    for number, (kit_dir, seed) in enumerate(_kits(root, out), start=1):
        made = [runs.run(root, kit_dir, arm, _scratch() / "tasks", runs_dir, seed=seed)
                for arm in ("S", "C")]
        keys = tasks.build(root, kit_dir, _scratch() / "tasks").keys
        plan = gate.stub_plan(kit_dir, keys, _scratch() / f"stub-{number}")
        for inputs in SETS:
            made.append(runs.run(
                root, kit_dir, "R", _scratch() / "tasks", runs_dir,
                reader=adapter.stub_reader(), seed=seed, budget=record.kept_budget("R"),
                inputs=inputs, env={"SPECFIRST_STUB_PLAN": str(plan)},
                name=f"R-stub-{number}-{inputs.replace(':', '-')}"))
        failed = [item for item in made if not item.passed]
        for item in failed:
            out(f"kit {number}: a run did not pass: {runs.lines(item)[:3]}")
        if failed:
            raise RuntimeError("a run of the gate did not pass")
        out(f"train kit {number}: arms S and C, the stub reader on {', '.join(SETS)}: "
            "passed")
    dev = runs.run(root, _scratch() / "kits-dev" / f"kit-{DEV:03d}", "S", _scratch() / "tasks",
                   _scratch() / "runs-dev", seed=genkits.kit_seed(gate2.SEED, DEV))
    out(f"dev kit {DEV}: arm S: {'passed' if dev.passed else 'FAILED'}")
    if not dev.passed:
        raise RuntimeError("the run on the dev kit did not pass")
    _STATE["kits"], _STATE["runs"] = kits_dir, runs_dir
    return kits_dir, runs_dir


def _made(root: Path, out: Out, unit: str = UNIT) -> rounds.Made:
    key = f"made:{unit}"
    if key not in _STATE:
        kits_dir, runs_dir = _runs(root, out)
        _STATE[key] = rounds.make(root, unit, 1, [runs_dir], kits_dir)
    return _STATE[key]  # type: ignore[return-value]


def _canary(root: Path, kit_dir: Path) -> str:
    canaries = runs.kit_canaries(root, kit_dir, [], "R", sha256_file(kit_dir / "kit.yaml"),
                                 None)
    return next(text for text, item in sorted(canaries.items.items())
                if item.source.startswith("kit:gold/") and len(text) >= 40)


def _gold_value(kit_dir: Path) -> str:
    return next(text for item in genkits.read_decisions(kit_dir)
                for text in roundcheck._texts(item.get("value")) if len(text) > 3)


def _copy_run(folder: Path, into: Path, change: Callable[[dict], None]) -> Path:
    target = into / folder.name
    shutil.copytree(folder, target)
    path = target / runs.RUN_JSON
    made = json.loads(path.read_text(encoding="utf-8"))
    change(made)
    path.write_text(json.dumps(made, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return target


def content(root: Path, out: Out) -> bool:
    """The honest record passes the content check; every refused kind is found."""
    made = _made(root, out)
    kits_dir, runs_dir = _runs(root, out)
    kit_dir = kits_dir / "kit-001"
    manifest = genkits.read_manifest(kit_dir)
    secrets = roundcheck.secrets_of(root, made.kit_folders)
    honest = roundcheck.problems(root, made.record, secrets)
    out(f"the record of {UNIT} on {KITS} kits: {len(honest)} problems"
        + (f" ({honest[0]})" if honest else ""))
    decision = str(genkits.read_decisions(kit_dir)[0]["id"])

    def dev_line_of_one_kit(r: dict) -> None:  # one dev kit's counts (ADR-016, d. 4)
        r["conditions"].update({"split": "dev", "kit_sets": "ledger"})
        r["kits"]["by_split"] = {"dev": KITS}
        r["lines"][0]["kits"] = 1

    def sealed_freeze(text: str | None) -> Callable[[dict], None]:
        def plant(r: dict) -> None:
            r["conditions"].update({"split": "sealed", "freeze": text, "kit_sets": "seeds"})
            r["kits"]["by_split"] = {"sealed": KITS}
        return plant

    def held_by(split: str, kit_sets: str | None) -> Callable[[dict], None]:
        def plant(r: dict) -> None:  # ADR-046, decision 8
            if split == "sealed":
                sealed_freeze("freeze-1")(r)
            r["conditions"].update({"split": split, "kit_sets": kit_sets})
            r["kits"]["by_split"] = {split: KITS}
        return plant

    in_record: dict[str, Callable[[dict], None]] = {
        "a kit ID": lambda r: r["kits"]["by_archetype"].update({manifest["id"]: 1}),
        "the SHA-256 of a kit.yaml": lambda r: r["conditions"].update(
            {"unit": sha256_file(kit_dir / genkits.MANIFEST)}),
        "a seed": lambda r: r["kits"]["by_split"].update({gate2.SEED: 1}),
        "a decision ID": lambda r: r["lines"][0]["reading"]["by_class"].update(
            {decision: r["lines"][0]["reading"]["by_class"]["house_default"]}),
        "a string of a gold decision value": lambda r: r["lines"][0].update(
            {"model": _gold_value(kit_dir)}),
        "a string of a run's canary list": lambda r: r["lines"][0].update(
            {"model": _canary(root, kit_dir)}),
        "a SHA-256 that is no hash of this checkout": lambda r: r["conditions"].update(
            {"machine": "0" * 64}),
        "a number that is not an integer": lambda r: r["lines"][0].update({"runs": 1.5}),
        "a string outside the closed lists": lambda r: r["lines"][0].update(
            {"model": "a-model-of-no-price-list"}),
        "fewer than 5 kits": dev_line_of_one_kit,
        "a kit of another split": lambda r: r["kits"]["by_split"].update({"dev": 1}),
        "names its freeze tag": lambda r: r["conditions"].update({"freeze": "freeze-1"}),
        "freeze (value): refused, a kit ID": sealed_freeze(manifest["id"]),
        "freeze: a sealed round names": sealed_freeze(None),
        "kit_sets: a train round holds no kit sets": held_by("train", "ledger"),
        "kit_sets: a sealed round is written by the exam job": held_by("sealed", "ledger"),
        "kit_sets: a dev or test round names how its kit sets are held": held_by("dev", None),
    }
    planted = []
    honest_sealed = copy.deepcopy(made.record)
    sealed_freeze("freeze-1")(honest_sealed)
    sealed = roundcheck.problems(root, honest_sealed, secrets)
    out(f"the same record as a sealed round with its freeze tag: {len(sealed)} problems")
    for reason, plant in in_record.items():
        record_ = copy.deepcopy(made.record)
        plant(record_)
        found = [p for p in roundcheck.problems(root, record_, secrets) if reason in p]
        planted.append(_holds(out, f"{reason}, in the record", found))
    # A committed record is checked with no kit given (lesson 117): the form of a kit ID.
    record_ = copy.deepcopy(honest_sealed)
    record_["conditions"]["freeze"] = KIT_FORM
    found = [p for p in rounds.content_problems(record_) if "the form of a kit ID" in p]
    planted.append(_holds(out, "a freeze tag of the form of a kit ID, no kit given", found))
    try:
        rounds.make(root, UNIT, 2, [runs_dir, _scratch() / "runs-dev"], kits_dir)
        found = []
    except rounds.RoundError as error:
        found = [str(error)] if "one split" in str(error) else []
    planted.append(_holds(out, "a round of a train and a dev kit", found))
    # In a run's record: the writer copies its labels as they are, the check refuses them
    # and nothing is written.
    source = runs_dir / "R-stub-1-docs"  # the stub reader on kit 1, the set docs
    in_run = {
        "a kit ID": ("model", manifest["id"]),
        "a seed": ("selection", genkits.kit_seed(gate2.SEED, 1)),
        "a string of a gold decision value": ("model", _gold_value(kit_dir)),
        "a decision ID": ("model", decision),
    }
    for number, (reason, (where, text)) in enumerate(in_run.items()):
        def change(made_run: dict, where: str = where, text: str = text) -> None:
            (made_run["reader"] if where == "model" else made_run["inputs"])[where] = text
        folder = _copy_run(source, _scratch() / f"planted-{number}", change)
        written_to = _scratch() / f"planted-out-{number}"
        try:
            rounds.write(root, rounds.make(root, UNIT, 2, [folder], kits_dir), written_to)
            found = []
        except rounds.RoundError as error:
            found = [str(error)] if reason in str(error) else []
        found = found if not written_to.exists() else []
        planted.append(_holds(out, f"{reason}, in a run's {where}", found))
    # The archetype of a kit, planted in a copy of its kit.yaml.
    kit_copy = _scratch() / "planted-kit" / kit_dir.name
    shutil.copytree(kit_dir, kit_copy)
    text = (kit_copy / genkits.MANIFEST).read_text(encoding="ascii")
    (kit_copy / genkits.MANIFEST).write_text(
        text.replace("archetype: PG-FIX", f"archetype: {PREFIX}0"), encoding="ascii")
    folder = _copy_run(source, _scratch() / "planted-kit-run", lambda m: m["kit"].update(
        {"kit_yaml_sha256": sha256_file(kit_copy / genkits.MANIFEST)}))
    try:
        rounds.write(root, rounds.make(root, UNIT, 2, [folder], kit_copy.parent),
                     _scratch() / "planted-kit-out")
        found = []
    except rounds.RoundError as error:
        found = [str(error)] if "canary list" in str(error) else []
    planted.append(_holds(out, "a canary string, as the archetype in a kit's kit.yaml",
                          found))
    return not honest and not sealed and all(planted)


def _line(made: dict, arm: str, selection: str = "docs") -> dict:
    return next(line for line in made["lines"]
                if line["arm"] == arm and line["selection"] == selection)


def _share(item: dict) -> str:
    return f"{item['right']}/{item['of']}"


def record_check(root: Path, out: Out) -> bool:
    """`specfirst round record` on the runs of the gate: its lines, written once, P1."""
    kits_dir, runs_dir = _runs(root, out)
    where = _scratch() / "rounds"
    argv = ["record", "--unit", UNIT, "--round", "1", "--runs", str(runs_dir), "--kits",
            str(kits_dir), "--out", str(where)]
    said: list[str] = []
    code = rounds.main(root, argv, said.append)
    for line in said:
        out(line)
    path = rounds.path_of(where, UNIT, 1)
    if code or not path.is_file():
        out(f"round record: exit {code}, no file")
        return False
    written = json.loads(path.read_text(encoding="ascii"))
    problems = []
    if written["conditions"]["split"] != "train" or written["kits"]["count"] != KITS:
        problems.append(f"{written['kits']['count']} kits of the split "
                        f"{written['conditions']['split']}, not {KITS} train kits")
    selections = {tasks.parse_inputs(name).selection for name in SETS}
    keys = sorted((line["arm"], line["selection"]) for line in written["lines"])
    wanted = sorted([("C", "docs"), ("S", "docs")] + [("R", name) for name in selections])
    if keys != wanted:
        problems.append(f"lines {keys}, not {wanted}")
    for line in written["lines"]:
        if line["runs"] != KITS or line["kits"] != KITS or line["spread"] is None:
            problems.append(f"line {line['arm']} {line['selection']}: {line['runs']} runs, "
                            f"{line['kits']} kits, spread {line['spread']}")
    control, reader = _line(written, "C"), _line(written, "R")
    person = _line(written, "R", tasks.parse_inputs("person").selection)
    extra = _line(written, "R", tasks.parse_inputs("extra:shells").selection)
    ceiling = written["ceiling"].get("C") or {}
    out(f"ceiling (arm C, docs): {ceiling.get('kits')} kits, values "
        f"{_share(ceiling.get('values', {'right': 0, 'of': 0}))}, twin cells "
        f"{_share(ceiling.get('cells_twin', {'right': 0, 'of': 0}))}")
    if not ceiling or ceiling["values"]["right"] != ceiling["values"]["of"] or ceiling[
            "cells_twin"]["right"] != ceiling["cells_twin"]["of"]:
        problems.append("arm C on docs does not score 100%")
    if control["gap"] is not None or reader["gap"] != {"values_pts": 0, "cells_twin_pts": 0}:
        problems.append(f"gap: arm C {control['gap']}, the stub reader {reader['gap']}")
    out(f"given by design: person {person['given']}, extra:shells {extra['given']}")
    if (person["given"] or {}).get("decisions") != KITS or person["reading"][
            "decisions"] != reader["reading"]["decisions"] - KITS:
        problems.append("the set person: tfl.output.include is not counted apart, once a kit")
    if (extra["given"] or {}).get("decisions", 0) <= KITS:
        problems.append("the set extra:shells gives no decision by its shells")
    for problem in problems:
        out(f"  {problem}")
    again = rounds.main(root, argv, said.append)
    out(f"written again: exit {again} ({said[-1]})")
    sealed_out = _scratch() / "rounds-freeze"
    frozen_code = rounds.main(root, [*argv[:-1], str(sealed_out), "--freeze", "freeze-1"],
                              said.append)
    refused = frozen_code == 1 and not sealed_out.exists() and "exam job" in said[-1]
    out(f"planted: round record --freeze: exit {frozen_code}, "
        f"{'nothing written' if not sealed_out.exists() else 'WRITTEN'} ({said[-1]})")
    made = rounds.make(root, UNIT, 1, [runs_dir], kits_dir)
    same = rounds.text_of(made.record) == path.read_text(encoding="ascii")
    out(f"made again from the same runs: {'the same bytes' if same else 'DIFFERENT bytes'}")
    module = rounds.make(root, MODULE, 1, [runs_dir], kits_dir)
    module_path = rounds.write(root, module, where)
    alone = _line(module.record, "S")["module"]["twin"]
    out(f"{MODULE}: kind {module.record['kind']}, arm S reaches {alone['outputs']} outputs "
        f"({alone['cells']} twin cells), {alone['owned']} wrong cells owned; "
        f"{module_path.relative_to(where).as_posix()}")
    module_ok = module.record["kind"] == "module" and alone["outputs"] == KITS
    return not problems and again == 1 and refused and same and module_ok


def _git(repo: Path, *args: str) -> None:
    env = {key: value for key, value in os.environ.items()
           if key not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
    env.update({"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_AUTHOR_NAME": "Gate", "GIT_AUTHOR_EMAIL": "test@example.invalid",
                "GIT_COMMITTER_NAME": "Gate", "GIT_COMMITTER_EMAIL": "test@example.invalid",
                "GIT_AUTHOR_DATE": "2026-01-01T00:00:00+00:00",
                "GIT_COMMITTER_DATE": "2026-01-01T00:00:00+00:00"})
    done = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=env)
    if done.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {done.stderr.strip()}")


def _commit(repo: Path, name: str, text: str, message: str) -> None:
    path = repo / "docs" / "rounds" / UNIT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "--quiet", "-m", message)


def frozen(root: Path, out: Out) -> bool:
    """No committed round file ever changed: the checkout, and plants on a repository of
    its own."""
    files = sorted(root.joinpath(*rounds.FOLDER).glob("*/round-*.json"))
    found = roundcheck.committed_problems(root)
    out(f"the checkout: {len(files)} round files; {len(found)} problems")
    for problem in found:
        out(f"  {problem}")
    repo = _scratch() / "history"
    repo.mkdir()
    _git(repo, "init", "--quiet", "-b", "main")
    _commit(repo, "round-001.json", "{}\n", "round 1")
    _commit(repo, "round-002.json", "{}\n", "round 2")
    units = frozenset({UNIT})
    honest = roundcheck.history_problems(repo, units)
    out(f"a repository of two rounds: {len(honest)} problems")
    planted = []

    def plant(name: str, steps: Callable[[], None], wanted: str) -> None:
        steps()
        hits = [p for p in roundcheck.history_problems(repo, units) if wanted in p]
        planted.append(_holds(out, name, hits))

    _git(repo, "branch", "start")
    plant("a round file changed", lambda: _commit(repo, "round-001.json", '{"a": 1}\n',
                                                  "change"), "round-001.json: changed")
    _git(repo, "reset", "--quiet", "--hard", "start")
    plant("a round file deleted", lambda: (
        _git(repo, "rm", "--quiet", f"docs/rounds/{UNIT}/round-002.json"),
        _git(repo, "commit", "--quiet", "-m", "delete")), "round-002.json: deleted")
    _git(repo, "reset", "--quiet", "--hard", "start")
    plant("a round file renamed", lambda: (
        _git(repo, "mv", f"docs/rounds/{UNIT}/round-002.json",
             f"docs/rounds/{UNIT}/round-003.json"),
        _git(repo, "commit", "--quiet", "-m", "rename")), "round-002.json: deleted")
    _git(repo, "reset", "--quiet", "--hard", "start")

    def two_contents() -> None:
        _git(repo, "checkout", "--quiet", "-b", "side")
        _commit(repo, "round-004.json", '{"side": 1}\n', "round 4 on a side")
        _git(repo, "checkout", "--quiet", "main")
        _commit(repo, "round-004.json", '{"main": 1}\n', "round 4 on main")
        _git(repo, "merge", "--quiet", "-s", "ours", "-m", "merge", "side")

    plant("one round file added twice, a merge keeps one", two_contents, "round-004.json")
    _git(repo, "reset", "--quiet", "--hard", "start")

    def merge_alone() -> None:  # review of read-1d, N2
        _git(repo, "checkout", "--quiet", "-b", "other", "start")
        (repo / "other.txt").write_text("other\n", encoding="ascii")
        _git(repo, "add", "-A")
        _git(repo, "commit", "--quiet", "-m", "other")
        _git(repo, "checkout", "--quiet", "main")
        _git(repo, "merge", "--quiet", "--no-ff", "--no-commit", "other")
        (repo / "docs" / "rounds" / UNIT / "round-001.json").write_text(
            '{"merge": 1}\n', encoding="ascii", newline="\n")
        _git(repo, "add", "-A")
        _git(repo, "commit", "--quiet", "-m", "a merge that alone changes round 1")

    plant("a merge that alone changes a round file", merge_alone, "round-001.json: changed")
    _git(repo, "reset", "--quiet", "--hard", "start")

    def quoted() -> None:  # review of read-1d, N3: git quotes this path unless -z
        folder = repo / "docs" / "rounds" / 'a"b'
        folder.mkdir()
        (folder / "round-001.json").write_text("{}\n", encoding="ascii", newline="\n")
        _git(repo, "add", "-A")
        _git(repo, "commit", "--quiet", "-m", "a folder git quotes")
        _git(repo, "rm", "--quiet", "-r", 'docs/rounds/a"b')
        _git(repo, "commit", "--quiet", "-m", "delete it")

    plant("a round file in a folder git quotes, deleted", quoted,
          "docs/rounds/?/round-001.json: deleted")
    files_held = _committed_files(root, out)
    return not found and not honest and all(planted) and files_held


def _committed_files(root: Path, out: Out) -> bool:
    """`committed_problems` on a repository of its own, the standard of the checkout linked
    in: every file of docs/rounds/ but the note is held to its name, its canonical text and
    the content check, and no problem repeats a refused string (review of read-1d, F1 and
    F3)."""
    repo = _scratch() / "committed"
    repo.mkdir()
    _git(repo, "init", "--quiet", "-b", "main")
    (repo / "standard").symlink_to(root / "standard", target_is_directory=True)
    examples = root / "standard" / "schemas" / "examples" / "round.examples.json"
    dev = json.loads(examples.read_text(encoding="ascii"))["valid"][0]["instance"]
    text = rounds.text_of(dev)

    def put(relative: str, content: str) -> None:
        path = repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="ascii", newline="\n")
        _git(repo, "add", "-A")
        _git(repo, "commit", "--quiet", "-m", relative)

    put("docs/rounds/README.md", "# Round records\n")
    put(f"docs/rounds/{UNIT}/round-001.json", text)
    honest = roundcheck.committed_problems(repo)
    out(f"a repository of a committed dev round and the note: {len(honest)} problems")
    _git(repo, "branch", "start")
    sealed = copy.deepcopy(dev)
    sealed["conditions"].update({"split": "sealed", "freeze": KIT_FORM, "kit_sets": "seeds"})
    sealed["kits"]["by_split"] = {"sealed": sealed["kits"]["count"]}
    sealed["round"] = 9
    shape = "a round file is docs/rounds/<unit>/round-<NNN>.json"
    plants = [
        ("a record directly in docs/rounds/", "docs/rounds/round-009.json",
         rounds.text_of(sealed), f"docs/rounds/round-009.json: {shape}"),
        ("a freeze tag of the form of a kit ID, committed", "docs/rounds/round-009.json",
         rounds.text_of(sealed), "docs/rounds/round-009.json: conditions/freeze (value): "
         "refused, a string of the form of a kit ID"),
        ("a round file misnamed", f"docs/rounds/{UNIT}/round-2.json", text,
         f"docs/rounds/{UNIT}/?: {shape}"),
        ("a round file one folder deeper", f"docs/rounds/{UNIT}/deeper/round-001.json", text,
         f"docs/rounds/{UNIT}/?/round-001.json: {shape}"),
        ("a round file not in the canonical form", f"docs/rounds/{UNIT}/round-004.json",
         json.dumps({**dev, "round": 4}), f"docs/rounds/{UNIT}/round-004.json: not in the "
         "canonical form"),
        ("a round file in the folder of no unit, named as a kit ID",
         f"docs/rounds/{KIT_FORM}/round-001.json", text,
         "docs/rounds/?/round-001.json: the record names another unit than its folder"),
    ]
    held, repeated = [], []
    for name, relative, content, wanted in plants:
        put(relative, content)
        found = roundcheck.committed_problems(repo)
        held.append(_holds(out, name, [p for p in found if p.startswith(wanted)]))
        repeated += [p for p in found if KIT_FORM in p or str(repo) in p]
        _git(repo, "reset", "--quiet", "--hard", "start")
        _git(repo, "clean", "--quiet", "-fdx")
    out(f"  problems that repeat a planted string or a folder of the machine: "
        f"{len(repeated)}")
    return not honest and all(held) and not repeated


def done(root: Path, out: Out) -> bool:
    folder = _STATE.get("scratch")
    cleanup()
    out(f"removed {folder}" if folder else "no scratch folder was made")
    return folder is None or not Path(str(folder)).exists()
