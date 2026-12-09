"""The checks of `specfirst gate exam-2`: sealed seeds that only the exam's job opens,
the job, counts only (issue #57; docs/decisions/ADR-041.md, decisions 10 to 16).

    seeds        kits/seeds/ of the checkout and every maintained file: no plaintext seed,
                 no private key (the acceptance "no plaintext seed in git"); then, with a
                 throwaway key pair in a scratch state, what the index and `encrypt`
                 refuse, and a seed in plaintext, whole or as one line, and a private key,
                 each planted in a scratch file
    not run      before the owner's steps (no recipient or seed, no secret): the job says
                 which step is missing, writes no kit and ends well; a wrong key fails
    refusals     each refusal before any kit is written: a train kit, a seen kit, fewer
                 than five kits, a round number already recorded, a sealed seed without a
                 freeze tag, a tag with a dev seed
    the job      five sealed kits of a throwaway seed; the round through a planted API;
                 the round records of #47, one per unit, after their content check; the
                 records committed to the scratch state, a second sealed exam of the
                 freeze is refused (the acceptance); the job's log, mask commands and
                 all, passes #47's content check (the acceptance), and a planted line of
                 each kind fails it without repeating what it holds
    workflow     .github/workflows/exam.yml against its rules, and a plant per rule this
                 part adds (the upload, the record step)

Each check first shows that it fails on what it is for (rule R5). Nothing is written
into the checkout: the key file, the seed files, the state, the kits, the runs and the
records lie in a scratch folder outside it, removed by the check `done`. The key pair
is drawn at random (age has no seeded key); nothing printed depends on it.
"""

from __future__ import annotations

import atexit
import hashlib
import json
import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path

import yaml

from specfirst.exam import job, seeds, workflow
from specfirst.gen import kits as genkits
from specfirst.gen import splits
from specfirst.gen.rng import seed_sha256

Out = Callable[[str], None]
# Throwaway seeds of 64 hexadecimal digits (no randomness: R4).
SEALED = hashlib.sha256(b"specfirst exam-2: a throwaway sealed seed of the gate").hexdigest()
DEV = hashlib.sha256(b"specfirst exam-2: a throwaway dev seed of the gate").hexdigest()
FREEZE = "gate-freeze-1"
KITS = [1, 2, 3, 4, 5]  # the kits of the sealed seed
DEV_KITS = [5, 7, 15, 16, 17]  # dev kits of a set by the split plan (genkits.SPLIT_PLAN)
UNIT = "tfl-ae-summary"
DATE = "2026-12-09"
CAP_USD = 10.0  # of the planted round: nothing is spent
_STATE: dict[str, object] = {}


def _scratch() -> Path:
    if "scratch" not in _STATE:
        _STATE["scratch"] = Path(tempfile.mkdtemp(prefix="specfirst-exam2-"))
        atexit.register(cleanup)  # also when the run is interrupted (Ctrl-C), not killed
    return _STATE["scratch"]  # type: ignore[return-value]


def cleanup() -> None:
    folder = _STATE.pop("scratch", None)
    if folder is not None:
        shutil.rmtree(str(folder), ignore_errors=True)
    _STATE.clear()


def done(root: Path, out: Out) -> bool:
    folder = _STATE.get("scratch")
    cleanup()
    out(f"removed {folder}" if folder else "no scratch folder was made")
    return folder is None or not Path(str(folder)).exists()


def _holds(out: Out, name: str, found: list[str] | bool, words: str = "") -> bool:
    """A plant holds when the check names it (a problem with `words`, or True)."""
    if isinstance(found, bool):
        out(f"  planted, {name}: " + ("refused" if found else "NOT REFUSED"))
        return found
    hit = [line for line in found if words in line]
    out(f"  planted, {name}: " + (f"refused ({hit[0]})" if hit else
                                  "NOT REFUSED: " + "; ".join(found[:3])))
    return bool(hit)


def _passes(out: Out, name: str, problems: list[str]) -> bool:
    out(f"  {name}: " + ("passes" if not problems else "FAILS: " + "; ".join(problems[:3])))
    return not problems


def _seed_file(name: str, text: str) -> Path:
    path = _scratch() / "seed-files" / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="ascii")
    return path


def _state(name: str = "state", seeded: bool = True) -> tuple[Path, dict[str, str]]:
    """A scratch state (kits/seeds/, kits/seen.yaml, docs/rounds/) with a throwaway key
    pair: the sealed seed `sealed-1` (kits KITS, the freeze FREEZE) and the dev seed
    `dev-1` (kits DEV_KITS), and the key's environment."""
    key = f"key:{name}"
    folder = _scratch() / name
    if key not in _STATE:
        (folder / "kits").mkdir(parents=True)
        splits.write(folder, [])
        public = seeds.keygen(_scratch() / f"{name}.key")
        identity = (_scratch() / f"{name}.key").read_text(encoding="ascii").strip()
        seeds.write(folder, {"recipient": None, "seeds": {}})
        if seeded:
            seeds.set_recipient(folder, public)
            seeds.encrypt(folder, "sealed-1", "sealed", str(_seed_file("sealed.seed", SEALED)),
                          KITS, FREEZE)
            seeds.encrypt(folder, "dev-1", "dev", str(_seed_file("dev.seed", DEV)), DEV_KITS)
        _STATE[key] = {seeds.KEY_VARIABLE: identity}
    return folder, _STATE[key]  # type: ignore[return-value]


# ---- seeds --------------------------------------------------------------------------------


def seeds_check(root: Path, out: Out) -> bool:
    good = _passes(out, "kits/seeds/ and every maintained file of the checkout",
                   seeds.problems(root))
    for line in seeds.lines(root)[:1]:
        out(f"  {line}")
    state, environ = _state()
    good = _passes(out, "a scratch state: two seeds encrypted to a throwaway key",
                   seeds.problems(state, names=[])) and good
    opened = seeds.open_seed(state, "dev-1", environ)
    good = _passes(out, "the seed opens with its key and is the seed of its index",
                   [] if opened == DEV + "\n" else ["it opens to another text"]) and good
    notes = state / "notes.md"
    plants = {
        "the seed file as a file": ((DEV + "\n"), "holds a seed in plaintext"),
        "the seed as one line of a file": (f"# a note\n{SEALED}\nmore\n",
                                           "holds a seed in plaintext"),
        "a kit's seed of a seen kit": (None, "holds a seed in plaintext"),
        "a private key": ("key: " + environ[seeds.KEY_VARIABLE] + "\n",
                          "holds a private age key"),
    }
    for name, (text, words) in plants.items():
        if text is None:  # the seen list names the kit by the SHA-256 of its seed
            kit_seed = genkits.kit_seed(DEV + "\n", 6)
            splits.write(state, [{"kit": seed_sha256(kit_seed), "split": "dev", "unit": UNIT,
                                  "by": "person", "read": "records", "date": DATE}])
            text = kit_seed
        notes.write_text(text, encoding="ascii")
        good = _holds(out, name, seeds.problems(state, names=["notes.md"]), words) and good
        notes.unlink()
        splits.write(state, [])
    extra = state / seeds.FOLDER / "spare.age"
    extra.write_text(seeds.ARMOR_BEGIN + "\n" + seeds.ARMOR_END + "\n", encoding="ascii")
    good = _holds(out, "a file the index does not list", seeds.problems(state, names=[]),
                  "a file the index does not list") and good
    extra.unlink()
    for name, call, words in (
            ("a second recipient", lambda: seeds.set_recipient(
                state, "age1" + "q" * 58), "has a recipient already"),
            ("a seed of fewer than 32 characters", lambda: seeds.encrypt(
                state, "short", "dev", str(_seed_file("short.seed", "a-short-seed")),
                DEV_KITS), "fewer than 32 characters"),
            ("a name written twice", lambda: seeds.encrypt(
                state, "dev-1", "dev", str(_seed_file("dev.seed", DEV)), DEV_KITS), "exists"),
            # Review N5 of read-1e: the kits and the freeze are written once with the seed.
            ("a train kit among a dev seed's kits", lambda: seeds.encrypt(
                state, "dev-2", "dev", str(_seed_file("dev-2.seed", DEV[::-1])),
                [1, 5, 7, 15, 16]), "kit 1 of the set is a train kit, not a dev kit"),
            ("a sealed seed that names no freeze", lambda: seeds.encrypt(
                state, "sealed-2", "sealed", str(_seed_file("sealed-2.seed", SEALED[::-1])),
                KITS), "a sealed seed names the one freeze it serves"),
            ("a freeze served by two sealed seeds", lambda: seeds.encrypt(
                state, "sealed-2", "sealed", str(_seed_file("sealed-2.seed", SEALED[::-1])),
                KITS, FREEZE), "is served by the seed 'sealed-1' already")):
        try:
            call()
            good = _holds(out, name, []) and good
        except seeds.SealError as error:
            good = _holds(out, name, [str(error)], words) and good
    index = seeds.load(state)
    saved = dict(index["seeds"]["dev-1"])
    index["seeds"]["dev-1"]["sha256"] = "0" * 64
    seeds.write(state, index)
    try:
        seeds.open_seed(state, "dev-1", environ)
        good = _holds(out, "an index whose SHA-256 is not the seed's", []) and good
    except seeds.SealError as error:
        good = _holds(out, "an index whose SHA-256 is not the seed's", [str(error)],
                      "not the one of") and good
    index["seeds"]["dev-1"] = {**saved, "freeze": FREEZE}
    seeds.write(state, index)
    good = _holds(out, "an index written by hand: a dev seed that names a freeze",
                  seeds.problems(state, names=[]), "a dev seed serves no freeze") and good
    index["seeds"]["dev-1"] = saved
    seeds.write(state, index)
    return good


# ---- before the owner's steps ---------------------------------------------------------------


def not_run_check(root: Path, out: Out) -> bool:
    from pyrage import x25519

    good = True
    empty, _ = _state("empty", seeded=False)
    seeded, _ = _state()
    cases = (
        ("no key pair, no seed, no secret", empty, {"GITHUB_ACTIONS": "true"},
         [job.NOTICE + job.NOT_RUN_SEEDS[len("exam: "):], job.NOT_RUN_SEEDS,
          job.NOTICE + job.NOT_RUN_KEY[len("exam: "):], job.NOT_RUN_KEY]),
        ("the seeds, no secret", seeded, {}, [job.NOT_RUN_KEY]),
    )
    for number, (name, state, env, expected) in enumerate(cases):
        printed: list[str] = []
        kits = _scratch() / f"not-run-{number}"
        code = job.write_kits(root, "sealed-1", kits, FREEZE, printed.append, env,
                              "1", state)
        ok = code == 0 and printed == expected and not kits.exists()
        out(f"  {name}: exit {code}, {len(printed)} lines, "
            + ("no kit written" if not kits.exists() else "KITS WRITTEN"))
        for line in printed:
            out(f"    {line}")
        good = ok and good
        logged = job.log_lines("\n".join(printed), job.secrets_of(root, "sealed-1", None, env,
                                                                  state))
        good = _passes(out, "its log, held to the content check",
                       [] if logged[-1] == "exam: ok" else logged) and good
    for step, words in ((lambda printed: job.run_round(
            root, "1", _scratch() / "no-kits", _scratch() / "no-work", 1.0, printed.append),
            "exam: round: no kits, not run"),
            (lambda printed: job.record_round(
                root, "1", _scratch() / "no-kits", _scratch() / "no-work",
                _scratch() / "no-rounds", None, printed.append),
             "exam: record: no kits, not run")):
        printed = []
        code = step(printed)
        good = _passes(out, f"the next step: {words}",
                       [] if code == 0 and printed == [words] else printed) and good
    wrong = {seeds.KEY_VARIABLE: str(x25519.Identity.generate())}
    printed = []
    code = job.write_kits(root, "sealed-1", _scratch() / "wrong-key", FREEZE,
                          printed.append, wrong, "1", seeded)
    good = _holds(out, "a key that is not the recipient's (fails, never reported)",
                  printed if code == 1 else [], "the key does not open the seed") and good
    return good


# ---- refusals -------------------------------------------------------------------------------


def _record(state: Path, unit: str, number: int, split: str, freeze: str | None) -> None:
    path = state / job.ROUNDS / unit / f"round-{number:03d}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"conditions": {"split": split, "freeze": freeze}}),
                    encoding="ascii")


def refusals_check(root: Path, out: Out) -> bool:
    """Each refusal of `exam kits`. The kits of a seed are written once with it and
    checked then; the job holds them to the same rules again, so the plants of the kits
    are an index written by hand around `encrypt`."""
    state, environ = _state()
    _record(state, UNIT, 2, "dev", None)
    seen = [{"kit": seed_sha256(genkits.kit_seed(DEV + "\n", 7)), "split": "dev",
             "unit": UNIT, "by": "person", "read": "records", "date": DATE}]
    cases = (
        ("a train kit (an index written by hand)", "dev-1", [2, 5, 7, 15, 16], None, None,
         "1", "exam: refused: kit 2 of the set is a train kit, not a dev kit"),
        ("a kit of the seed on the seen list", "dev-1", None, seen, None, "1",
         "exam: refused: kit 7 of the set is on the seen list"),
        ("fewer than five kits (an index written by hand)", "dev-1", [5, 7, 15, 16], None,
         None, "1", "exam: refused: an exam takes at least 5 kits"),
        ("a round number already recorded", "dev-1", None, None, None, "2",
         "exam: refused: round 2 is recorded already (1 unit)"),
        ("a sealed seed without a freeze tag", "sealed-1", None, None, None, "1",
         "exam: refused: a sealed seed needs a freeze tag"),
        ("a sealed seed under another freeze", "sealed-1", None, None, "gate-freeze-2", "1",
         "exam: refused: the seed sealed-1 serves another freeze"),
        ("a freeze tag with a dev seed", "dev-1", None, None, FREEZE, "1",
         "exam: refused: a freeze tag is for a sealed seed only"),
    )
    good = True
    saved = seeds.load(state)
    for number, (name, seed, kits, rows, freeze, round_text, expected) in enumerate(cases):
        if kits is not None:
            index = seeds.load(state)
            index["seeds"][seed]["kits"] = kits
            seeds.write(state, index)
        splits.write(state, rows or [])
        printed: list[str] = []
        folder = _scratch() / f"refused-{number}"
        code = job.write_kits(root, seed, folder, freeze, printed.append, environ,
                              round_text, state)
        hit = code == 1 and expected in printed and not folder.exists()
        good = _holds(out, f"{name}; no kit written", [expected] if hit else printed,
                      expected) and good
        seeds.write(state, saved)
    splits.write(state, [])
    shutil.rmtree(state / job.ROUNDS)
    return good


# ---- the job --------------------------------------------------------------------------------


def _replies(root: Path, folders: list[Path]):
    """One planted answer per kit, in the order of the round: gold, read right."""
    from specfirst.compile import catalog as catalogs
    from specfirst.harness import api
    from specfirst.harness import task as tasks

    catalog = catalogs.load(catalogs.default_dir(root))
    replies = []
    for folder in folders:
        keys = tasks.build(root, folder, _scratch() / "planted-tasks").keys
        replies.append(api.planted_ok(api.planted_message(
            api.planted_reply(folder, catalog, keys))))
    return api.Planted(replies)


def job_check(root: Path, out: Out) -> bool:
    from specfirst.score import rounds

    state, environ = _state()
    environ = {**environ, "GITHUB_ACTIONS": "true"}  # the mask commands, as in the runner
    kits, work, records = _scratch() / "kits", _scratch() / "work", _scratch() / "rounds"
    log: list[str] = []
    code = job.write_kits(root, "sealed-1", kits, FREEZE, log.append, environ, "1",
                          state)
    folders = job.kit_folders(kits)
    good = _passes(out, f"exam kits: {len(folders)} sealed kits written",
                   [] if code == 0 and len(folders) == 5 and {
                       genkits.read_manifest(folder)["split"] for folder in folders} == {
                       "sealed"} else log[-3:])
    planted = _replies(root, folders)
    # A run starts only while what is spent and a reserve of at least USD 1 for the next
    # run stay under the cap (ledger.may_start): the cap of read-2c's gate, USD 10.
    code = job.run_round(root, "1", kits, work, CAP_USD, log.append, "live", planted)
    good = _passes(out, "exam round: the reader through a planted API, counts only",
                   [] if code == 0 else log[-2:]) and good
    code = job.record_round(root, "1", kits, work, records, FREEZE, log.append)
    written = sorted(records.rglob("round-*.json"))
    good = _passes(out, f"exam record: {len(written)} round records, written once",
                   [] if code == 0 and written else log[-2:]) and good
    for path in written:
        record = json.loads(path.read_text(encoding="ascii"))
        out(f"    {path.relative_to(records).as_posix()}: split "
            f"{record['conditions']['split']}, freeze {record['conditions']['freeze']}, "
            f"{record['kits']['count']} kits, {len(record['lines'])} lines, left out "
            f"{job.left_out(record)} (set_unknown {record['left_out']['set_unknown']})")
        good = _passes(out, "    #47's check of a committed record",
                       rounds.content_problems(record)) and good
    for line in log:
        if not line.startswith(job.MASK):
            out(f"  | {line}")
    out(f"  | ({sum(1 for line in log if line.startswith(job.MASK))} mask commands, which "
        "the runner takes and never shows)")
    secrets = job.secrets_of(root, "sealed-1", kits, environ, state)
    content = job.content_of(root, folders)
    checked = job.log_lines("\n".join(log), secrets, content)
    good = _passes(out, "the job's log passes #47's content check (acceptance)",
                   [] if checked[-1] == "exam: ok" else checked) and good
    good = _log_plants(out, log, secrets, content, folders) and good
    for path in written:  # committed, as the owner commits them
        target = state / job.ROUNDS / path.relative_to(records)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, target)
    again: list[str] = []
    code = job.write_kits(root, "sealed-1", _scratch() / "again", FREEZE, again.append,
                          environ, "2", state)
    expected = (f"exam: refused: a sealed round of the freeze {FREEZE} exists "
                f"({len(written)} record{'' if len(written) == 1 else 's'})")
    good = _holds(out, "a second sealed exam of the freeze (acceptance)",
                  again if code == 1 and not (_scratch() / "again").exists() else [],
                  expected) and good
    return good


def _log_plants(out: Out, log: list[str], secrets: dict, content, folders: list[Path]) -> bool:
    manifest = genkits.read_manifest(folders[0])
    canary = sorted(content.canaries.items)[0] if content.canaries.items else "none"
    value = sorted(content.values)[0] if content.values else "none"
    decision = sorted(content.decision_ids)[0]
    kit_yaml = hashlib.sha256((folders[0] / genkits.MANIFEST).read_bytes()).hexdigest()
    plants = {
        "a kit ID as a seed's name": f"exam: the seed {manifest['id']} is not in "
                                     "kits/seeds/seeds.yaml",
        "a decision ID as a freeze tag": f"exam: sealed for the freeze {decision}",
        "the SHA-256 of a kit.yaml as a freeze tag": f"exam: sealed for the freeze {kit_yaml}",
        "a gold value as a seed's name": f"exam: the seed {value} is not in "
                                         "kits/seeds/seeds.yaml",
        "a line of the seed": f"exam: ok {SEALED}",
        "a kit's seed": "exam: ok " + genkits.kit_seed(SEALED + "\n", 3).replace("\n", ""),
        "the study ID": f"exam: {manifest['study']['id']}",
        "a canary of the kits": f"exam: {canary}",
        "a line of another form": "exam: 5 kits written (sealed), the first is kit-001",
        "a mask of another string": job.MASK + "something-else",
    }
    good = True
    texts = [item for items in secrets.values() for item in items] + [
        manifest["id"], decision, kit_yaml, value, canary]
    for name, line in plants.items():
        found = job.log_problems("\n".join([*log, line]), secrets, content)
        quiet = not any(text in problem for problem in found for text in texts if text)
        good = _holds(out, name, found if quiet else ["a problem line repeats it"],
                      f"line {len(log) + 1} ") and good
    return good


# ---- the workflow -------------------------------------------------------------------------


def workflow_check(root: Path, out: Out) -> bool:
    good = _passes(out, workflow.PATH, workflow.check(root))
    flow = yaml.safe_load((root / workflow.PATH).read_text(encoding="ascii"))

    def steps(item: dict) -> list[dict]:
        return item["jobs"]["exam"]["steps"]

    def step(item: dict, words: str) -> dict:
        return next(s for s in steps(item) if words in str(s.get("run") or ""))

    def second_upload(item):
        steps(item).append(dict(steps(item)[-1]))

    def upload_kits(item):
        steps(item)[-1]["with"] = {**steps(item)[-1]["with"], "path": "${{ runner.temp }}/kits"}

    def key_in_record(item):
        step(item, "exam record")["env"]["SPECFIRST_SEED_KEY"] = (
            "${{ secrets.SPECFIRST_SEED_KEY }}")

    def records_elsewhere(item):
        step(item, "exam check")["run"] += 'cp -R "$RUNNER_TEMP/kits" "$RUNNER_TEMP/rounds"\n'

    def no_record_step(item):
        steps(item).remove(step(item, "exam record"))

    for name, plant, words in (
            ("a second upload", second_upload, "the one upload is the last step"),
            ("an upload of the kits", upload_kits, "the one upload is the last step"),
            ("a key in the record step", key_in_record, "runs one of the scripts"),
            ("the kits copied into the records' folder", records_elsewhere,
             "named by RECORD_SCRIPT alone"),
            ("no record step", no_record_step, "one of each")):
        item = yaml.safe_load(yaml.safe_dump(flow))
        plant(item)
        good = _holds(out, name, workflow.problems(yaml.safe_dump(item, sort_keys=False)),
                      words) and good
    return good
