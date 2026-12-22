"""The checks of `specfirst gate exam-2`: sealed seeds that only the exam's job opens,
the job, counts only (issue #57; docs/decisions/ADR-041.md, decisions 10 to 16).

    seeds        kits/seeds/ of the checkout, every maintained file and every blob of its
                 history: no plaintext seed, no private key (the acceptance "no plaintext
                 seed in git"); then, with a throwaway key pair in a scratch state, what
                 the index and `encrypt` refuse, and a seed in plaintext (the file, a
                 line, inside a line, the set seed of a seen kit, in a removed commit)
                 and a private key, each planted in a scratch file or repository
    not run      before the owner's steps (no recipient or seed, no secret): the job says
                 which step is missing, writes no kit and ends well; a wrong key fails
    refusals     each refusal before any kit is written: a train kit, a seen kit, fewer
                 than five kits, a round number already recorded, a sealed seed without a
                 freeze tag or under another, a tag with a dev seed, a sealed seed whose
                 code is not that of its freeze tag's commit (a unit's skill changed, the
                 scorer changed, a module of the top folder on one side only, a tag the
                 repository lacks; review N9), one seed under two names, a sealed seed
                 while its kits would be written in the test-only stand-in h0-test
                 (ADR-041, the amendment of 2026-12-13; the other rows of the sealed
                 seed pass the keyword `allow_test_only`, so each shows its own
                 refusal), and a second sealed exam of a freeze once its record is
                 committed (the acceptance)
    the job      the steps of the workflow, each a process of its own whose output
                 (stdout and stderr) is the log, as `2>&1 | tee` makes it: five dev kits
                 of a throwaway seed, the round through a planted API, the round records
                 of #47 after their content check; the log passes #47's content check
                 (the acceptance), the seed's mask commands go past it, and a planted line
                 of each kind fails it without repeating what it holds, a line printed
                 past the job's printer too; each record of the dev round scores a line.
                 Then a sealed round of the throwaway sealed seed, on a scratch repository
                 whose freeze tag holds the checkout's code: its records kept, each
                 sealed with the tag; the same runs against a tag whose commit changes
                 the scorer keep none (review N9); a second sealed exam of the freeze
                 refused on the records the job wrote (the acceptance, review P2-N5); its
                 log passes #47's content check (ADR-041, the amendment of 2026-12-11).
                 The driver of the steps passes `allow_test_only=True` to the kits step
                 and the record step, a constant no input sets, so the sealed kits of the
                 stand-in are written and their round is recorded; the record step as the
                 job calls it, without the keyword, keeps no record of them
                 (`rounds.make`; the amendment of read-3d); no dev kit's manifest names a
                 test-only family, and every sealed kit's names the one
                 `job.test_only_family` gives (the amendment of 2026-12-13)
    workflow     .github/workflows/exam.yml against its rules, and a plant per rule this
                 part adds

Each check first shows that it fails on what it is for (rule R5). Nothing is written
into the checkout: the key file, the seed files, the state, the kits, the runs and the
records lie in a scratch folder outside it, removed by the check `done`. The key pair
is drawn at random (age has no seeded key); nothing printed depends on it.
"""

from __future__ import annotations

import atexit
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import yaml

from specfirst.exam import freeze as freezes
from specfirst.exam import job, seeds, workflow
from specfirst.gen import kits as genkits
from specfirst.gen import splits
from specfirst.gen.rng import seed_sha256

Out = Callable[[str], None]
# Throwaway seeds of 64 hexadecimal digits (no randomness: R4).
SEALED = hashlib.sha256(b"specfirst exam-2: a throwaway sealed seed of the gate").hexdigest()
DEV = hashlib.sha256(b"specfirst exam-2: a throwaway dev seed of the gate").hexdigest()
# A seed of no index: a seen kit of its set is all the repository could name of it.
OTHER = hashlib.sha256(b"specfirst exam-2: a seed of a seen kit only").hexdigest()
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


def _git(folder: Path, *words: str) -> None:
    """git in a scratch repository of the gate, never the caller's (lesson 98)."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update({"GIT_AUTHOR_NAME": "gate", "GIT_AUTHOR_EMAIL": "test@example.invalid",
                "GIT_COMMITTER_NAME": "gate", "GIT_COMMITTER_EMAIL": "test@example.invalid",
                "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
    subprocess.run(["git", *words], cwd=folder, env=env, check=True, capture_output=True)


SCORER = "src/specfirst/score/rounds.py"  # a file of the scorer, in no unit's hash

# The refusal of a sealed seed while the held-out family is the test-only stand-in
# (ADR-041, the amendment of 2026-12-13; until gen-3c).
TEST_ONLY_REFUSED = ("exam: refused: the sealed kits would be written in the test-only "
                     "family h0-test")


NEW_PART = "yaml.py"  # a module of the top folder: `python -m` imports it first (P11-F1)


def _freeze_repo(root: Path, name: str = "freeze", change: str | None = None) -> Path:
    """A scratch repository with the checkout's held paths (`freeze.held_paths`) in one
    commit, tagged FREEZE (review N9): as they are; with a line added to the skill of UNIT
    (`change="unit"`) or to a file of the scorer (`change="scorer"`); with a module of the
    top folder the checkout lacks (`change="new"`); or with no tag (`change="none"`)."""
    folder = _scratch() / name
    if f"repo:{name}" not in _STATE:
        folder.mkdir(parents=True)
        for relative in freezes.held_paths(root):
            (folder / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / relative, folder / relative)
        changed = {"unit": f"skills/{UNIT}/SKILL.md", "scorer": SCORER,
                   "new": NEW_PART}.get(str(change))
        if changed:
            path = folder / changed
            path.parent.mkdir(parents=True, exist_ok=True)
            added = b"\n# A line the checkout does not have.\n"
            path.write_bytes((path.read_bytes() if path.exists() else b"") + added)
        _git(folder, "init", "-q", "-b", "main")
        _git(folder, "add", "-A")
        _git(folder, "commit", "-q", "-m", "the freeze")
        if change != "none":
            _git(folder, "tag", FREEZE)
        _STATE[f"repo:{name}"] = True
    return folder


# ---- seeds --------------------------------------------------------------------------------


def seeds_check(root: Path, out: Out) -> bool:
    _STATE["root"] = root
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
    seen_other = [{"kit": seed_sha256(genkits.kit_seed(OTHER + "\n", 6)), "split": "dev",
                   "unit": UNIT, "by": "person", "read": "records", "date": DATE}]
    plants = {
        "the seed file as a file": ((DEV + "\n"), None, "holds a seed in plaintext"),
        "the seed as one line of a file": (f"# a note\n{SEALED}\nmore\n", None,
                                           "holds a seed in plaintext"),
        "the seed inside a line": (f'SEED = "{SEALED}"  # in a test\n', None,
                                   "holds a seed in plaintext"),
        "the seed inside a run of hexadecimal digits": (f"0x{DEV}ff\n", None,
                                                        "holds a seed in plaintext"),
        "a kit's seed of a seen kit": (genkits.kit_seed(OTHER + "\n", 6), seen_other,
                                       "holds a seed in plaintext"),
        "the seed of the set of a seen kit, on a command line": (
            f"specfirst gen kits --seed {OTHER} --out kits\n", seen_other,
            "holds a seed in plaintext"),
        "a private key": ("key: " + environ[seeds.KEY_VARIABLE] + "\n", None,
                          "holds a private age key"),
    }
    for name, (text, rows, words) in plants.items():
        splits.write(state, rows or [])
        notes.write_text(text, encoding="ascii")
        good = _holds(out, name, seeds.problems(state, names=["notes.md"]), words) and good
        notes.unlink()
        splits.write(state, [])
    good = _history(state, out) and good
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
                KITS, FREEZE), "is served by the seed 'sealed-1' already"),
            ("a freeze tag a round record refuses", lambda: seeds.encrypt(
                state, "sealed-2", "sealed", str(_seed_file("sealed-2.seed", SEALED[::-1])),
                KITS, "catalog@4"), "a sealed seed names the one freeze it serves"),
            ("the seed of a dev seed as a sealed seed", lambda: seeds.encrypt(
                state, "sealed-2", "sealed", str(_seed_file("dev.seed", DEV)), KITS,
                "gate-freeze-2"), "is the seed 'dev-1' already")):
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
    index["seeds"]["dev-2"] = {**saved, "sha256": seeds.digest(SEALED + "\n")}
    seeds.write(state, index)
    good = _holds(out, "an index written by hand: the sealed seed also a dev seed",
                  seeds.problems(state, names=[]), "are one seed") and good
    del index["seeds"]["dev-2"]
    seeds.write(state, index)
    return good


def _history(state: Path, out: Out) -> bool:
    """The history of the checkout passes; a seed committed and removed in a scratch
    repository of the state is found in its history."""
    found = seeds.lines(_STATE["root"], history=True)  # type: ignore[arg-type]
    good = _passes(out, "every blob of the history of the checkout",
                   [] if found[-1] == "seeds: ok" else found[1:4])
    out(f"  {next(line for line in found if line.startswith('seeds: the history'))}")
    repository = _scratch() / "history"
    shutil.copytree(state, repository)
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("GIT_")}  # never the caller's repository (lesson 98)
    env.update({"GIT_AUTHOR_NAME": "gate", "GIT_AUTHOR_EMAIL": "test@example.invalid",
                "GIT_COMMITTER_NAME": "gate", "GIT_COMMITTER_EMAIL": "test@example.invalid",
                "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})

    def git(*words: str) -> None:
        subprocess.run(["git", *words], cwd=repository, env=env, check=True,
                       capture_output=True)
    git("init", "-q", "-b", "main")
    git("add", "-A")
    git("commit", "-q", "-m", "the state")
    (repository / "notes.md").write_text(f"seed: {DEV}\n", encoding="ascii")
    git("add", "notes.md")
    git("commit", "-q", "-m", "a seed, by mistake")
    git("rm", "-q", "notes.md")
    git("commit", "-q", "-m", "the seed removed")
    now = seeds.problems(repository)
    old, _ = seeds.history_problems(repository)
    return _holds(out, "a seed committed and removed later (the tree is clean: "
                  f"{len(now)} problems)", old if not now else [], "notes.md") and good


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
        ("a sealed exam whose unit differs at its freeze tag's commit (review N9)",
         "sealed-1", "unit", None, FREEZE, "1",
         f"exam: refused: the unit {UNIT} differs from the freeze {FREEZE}"),
        ("a sealed exam whose scorer differs at its freeze tag's commit, in no unit's "
         "hash (review N9)", "sealed-1", "scorer", None, FREEZE, "1",
         f"exam: refused: src/ differs from the freeze {FREEZE}"),
        ("a sealed exam whose freeze tag holds a module of the top folder the checkout "
         "lacks, which `python -m` imports first (fail closed, review N9 and P11-F1)",
         "sealed-1", "new", None, FREEZE, "1",
         f"exam: refused: {freezes.OTHER} differs from the freeze {FREEZE}"),
        ("a freeze tag the repository does not hold (review N9)", "sealed-1", "no tag",
         None, FREEZE, "1", f"exam: refused: the freeze {FREEZE} is no tag of the "
         "repository"),
        ("the sealed seed also a dev seed (an index written by hand)", "sealed-1", "twice",
         None, FREEZE, "1", "exam: refused: the seed sealed-1 is also the seed dev-2 of the "
         "index"),
        ("a sealed seed while its kits would be written in the test-only stand-in "
         "(ADR-041, the amendment of 2026-12-13)", "sealed-1", None, None, FREEZE, "1",
         TEST_ONLY_REFUSED),
        ("a second sealed exam of the freeze, its record committed (acceptance)",
         "sealed-1", "recorded", None, FREEZE, "4",
         f"exam: refused: a sealed round of the freeze {FREEZE} exists (1 record)"),
    )
    good = True
    saved = seeds.load(state)
    repos = {"unit": ("freeze-unit", "unit"), "scorer": ("freeze-scorer", "scorer"),
             "new": ("freeze-new", "new"), "no tag": ("freeze-none", "none")}
    for number, (name, seed, kits, rows, freeze, round_text, expected) in enumerate(cases):
        repo = _freeze_repo(root, *repos.get(str(kits), ("freeze", None)))
        if kits == "recorded":
            _record(state, UNIT, 3, "sealed", FREEZE)
        elif kits == "twice":
            index = seeds.load(state)
            index["seeds"]["dev-2"] = {**index["seeds"]["dev-1"],
                                       "sha256": index["seeds"]["sealed-1"]["sha256"]}
            seeds.write(state, index)
        elif isinstance(kits, list):
            index = seeds.load(state)
            index["seeds"][seed]["kits"] = kits
            seeds.write(state, index)
        splits.write(state, rows or [])
        printed: list[str] = []
        folder = _scratch() / f"refused-{number}"
        # Each row's own refusal stops the job: the throwaway seed's kits are let through
        # the test-only stand-in but in the row that plants that refusal (ADR-041, the
        # amendment of 2026-12-13; gen-3c, with the real family, drops that row).
        code = job.write_kits(root, seed, folder, freeze, printed.append, environ,
                              round_text, state, repo=repo,
                              allow_test_only=expected != TEST_ONLY_REFUSED)
        hit = code == 1 and expected in printed and not folder.exists()
        good = _holds(out, f"{name}; no kit written", [expected] if hit else printed,
                      expected) and good
        seeds.write(state, saved)
    splits.write(state, [])
    shutil.rmtree(state / job.ROUNDS)
    return good


# ---- the job --------------------------------------------------------------------------------


# The steps of the workflow, each run as `python -m specfirst exam <step>` runs it (the
# planted API in place of the real one, a file in place of descriptor 3), in a process
# of its own: its stdout and stderr together are the log, as `2>&1 | tee` makes it.
DRIVER = r"""
import json
import sys
from pathlib import Path

import specfirst
from specfirst.exam import job, sealgate
from specfirst.gen import kits as genkits

step, given = sys.argv[1], json.loads(sys.argv[2])
root = Path(given["root"])
if not Path(specfirst.__file__).resolve().is_relative_to(root.resolve()):
    print("exam: FAILED (NotThisCheckout)")  # the installed specfirst is another tree's
    sys.exit(3)
if step == "kits":
    with open(given["masks"], "a", encoding="ascii") as masks:
        code = job.write_kits(root, given["name"], Path(given["out"]), given["freeze"],
                              print, None, given["round"], Path(given["state"]),
                              lambda line: masks.write(line + "\n"),
                              Path(given["repo"]) if given.get("repo") else None,
                              allow_test_only=True)  # a constant: no input sets it
elif step == "round":
    folders = job.kit_folders(Path(given["kits"]))
    code = job.run_round(root, given["round"], Path(given["kits"]), Path(given["work"]),
                         given["cap"], print, "live", sealgate._replies(root, folders))
else:
    code = job.record_round(root, given["round"], Path(given["kits"]), Path(given["work"]),
                            Path(given["out"]), given["freeze"], print,
                            Path(given["repo"]) if given.get("repo") else None,
                            allow_test_only=True)
    if given.get("past_the_printer"):
        print(genkits.read_manifest(job.kit_folders(Path(given["kits"]))[0])["id"])
sys.exit(code)
"""


def _step(root: Path, step: str, given: dict, environ: dict[str, str]) -> tuple[int, str]:
    env = {key: value for key, value in os.environ.items()
           if key not in (seeds.KEY_VARIABLE, "ANTHROPIC_API_KEY")}
    env.update({**environ, "GITHUB_ACTIONS": "true"})
    done = subprocess.run([sys.executable, "-I", "-u", "-c", DRIVER, step,
                           json.dumps({"root": str(root), **given})],
                          cwd=root, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, check=False)
    return done.returncode, done.stdout.decode("utf-8", "replace")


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


def _sealed_marks() -> list[str]:
    """The test-only families a sealed kit's manifest names: the stand-in h0-test until
    gen-3c writes the held-out family, none after (ADR-049, decision 4)."""
    family = job.test_only_family("sealed")
    return [family] if family else []


def job_check(root: Path, out: Out) -> bool:
    from specfirst.score import rounds

    state, environ = _state()
    kits, work, records = _scratch() / "kits", _scratch() / "work", _scratch() / "rounds"
    masks = _scratch() / "masks.txt"
    log = ""
    code, text = _step(root, "kits", {"name": "dev-1", "out": str(kits), "freeze": None,
                                      "round": "1", "state": str(state),
                                      "masks": str(masks)}, environ)
    log += text
    folders = job.kit_folders(kits)
    good = _passes(out, f"exam kits: {len(folders)} dev kits written, a process of its own",
                   ([f"{folder.name} is marked test-only {job.test_only_marks(folder)}"
                     for folder in folders if job.test_only_marks(folder)])
                   if code == 0 and len(folders) == 5 and {
                       genkits.read_manifest(folder)["split"] for folder in folders} == {
                       "dev"} else text.splitlines()[-3:])
    code, text = _step(root, "round", {"kits": str(kits), "work": str(work), "round": "1",
                                       "cap": CAP_USD}, {})
    log += text
    good = _passes(out, "exam round: the reader through a planted API, counts only",
                   [] if code == 0 else text.splitlines()[-2:]) and good
    code, text = _step(root, "record", {"kits": str(kits), "work": str(work),
                                        "out": str(records), "round": "1", "freeze": None},
                       {})
    log += text
    written = sorted(records.rglob("round-*.json"))
    good = _passes(out, f"exam record: {len(written)} round records, written once",
                   [] if code == 0 and written else text.splitlines()[-2:]) and good
    unscored = []
    for path in written:
        record = json.loads(path.read_text(encoding="ascii"))
        if not record["lines"]:
            unscored.append(f"{record['unit']} scores no line")
        out(f"    {path.relative_to(records).as_posix()}: split "
            f"{record['conditions']['split']}, freeze {record['conditions']['freeze']}, "
            f"{record['kits']['count']} kits, {len(record['lines'])} lines, left out "
            f"{job.left_out(record)} (set_unknown {record['left_out']['set_unknown']})")
        good = _passes(out, "    #47's check of a committed record",
                       rounds.content_problems(record)) and good
    # ADR-041, decision 14 as amended on 2026-12-11: the wait of sealed exams is lifted
    # because the job's records score the API reader's runs; a record that scores none
    # would make a sealed exam close its freeze for no score.
    good = _passes(out, "each record of the dev round scores a line (a sealed exam is "
                   "worth its freeze)", unscored if written else ["no record"]) and good
    for line in log.splitlines():
        out(f"  | {line}")
    mask_lines = masks.read_text(encoding="ascii").splitlines() if masks.exists() else []
    good = _passes(out, f"the seed's mask commands past the log: {len(mask_lines)} in their "
                   f"own file, {sum(job.MASK in line for line in log.splitlines())} in the log",
                   [] if mask_lines and all(line.startswith(job.MASK) for line in mask_lines)
                   and job.MASK not in log else ["a mask command in the log, or none"]) and good
    secrets = job.secrets_of(root, "dev-1", kits, environ, state)
    content = job.content_of(root, folders)
    checked = job.log_lines(log, secrets, content)
    good = _passes(out, "the job's log, the output of its processes, passes #47's content "
                   "check (acceptance)", [] if checked[-1] == "exam: ok" else checked) and good
    code, text = _step(root, "record", {"kits": str(kits), "work": str(work),
                                        "out": str(_scratch() / "rounds-again"), "round": "1",
                                        "freeze": None, "past_the_printer": True}, {})
    good = _holds(out, "a kit ID printed past the job's printer, in the output of its "
                  "process", job.log_problems(log + text, secrets, content),
                  "holds a kit ID") and good
    good = _log_plants(out, log, secrets, content, folders) and good
    return _sealed_round(root, out, state, environ) and good


def _sealed_round(root: Path, out: Out, state: Path, environ: dict[str, str]) -> bool:
    """A sealed round (review P2-N5 and N9; ADR-041, the amendment of 2026-12-11): the
    throwaway seed `sealed-1` and its freeze FREEZE, a tag of a scratch repository that
    holds the checkout's code. Its records are kept, each sealed with the tag; the same
    runs against a tag whose commit changes the scorer keep none; a second sealed exam of the
    freeze is refused on the records the job wrote; its log passes #47's content check."""
    from specfirst.score import rounds

    repo, other = _freeze_repo(root), _freeze_repo(root, "freeze-scorer", "scorer")
    kits, work = _scratch() / "sealed-kits", _scratch() / "sealed-work"
    records, refused = _scratch() / "sealed-rounds", _scratch() / "sealed-rounds-refused"
    masks = _scratch() / "sealed-masks.txt"
    out("  a sealed round:")
    log = ""
    # The throwaway seed's kits are of the test-only stand-in h0-test, as every sealed kit
    # until gen-3c: the gate's driver lets them through with the constant
    # `allow_test_only=True`, which no input sets (ADR-041, the amendment of 2026-12-13),
    # and their round too (the amendment of read-3d).
    code, text = _step(root, "kits", {"name": "sealed-1", "out": str(kits), "freeze": FREEZE,
                                      "round": "2", "state": str(state), "masks": str(masks),
                                      "repo": str(repo)}, environ)
    log += text
    folders = job.kit_folders(kits)
    good = _passes(out, f"exam kits: {len(folders)} sealed kits written, the code that of "
                   f"the freeze {FREEZE}",
                   ([f"{folder.name} is marked {job.test_only_marks(folder)}, not "
                     f"{_sealed_marks()}" for folder in folders
                     if job.test_only_marks(folder) != _sealed_marks()])
                   if code == 0 and len(folders) == len(KITS) and {
                       genkits.read_manifest(folder)["split"] for folder in folders} == {
                       "sealed"} and f"exam: the code is that of the freeze {FREEZE}"
                   in text.splitlines() else text.splitlines()[-3:])
    code, text = _step(root, "round", {"kits": str(kits), "work": str(work), "round": "2",
                                       "cap": CAP_USD}, {})
    log += text
    good = _passes(out, "exam round: the sealed kits through a planted API",
                   [] if code == 0 else text.splitlines()[-2:]) and good
    code, text = _step(root, "record", {"kits": str(kits), "work": str(work),
                                        "out": str(records), "round": "2", "freeze": FREEZE,
                                        "repo": str(repo)}, {})
    log += text
    written = sorted(records.rglob("round-*.json"))
    problems = [] if code == 0 and written else text.splitlines()[-2:]
    for path in written:
        record = json.loads(path.read_text(encoding="ascii"))
        conditions = record["conditions"]
        out(f"    {path.relative_to(records).as_posix()}: split {conditions['split']}, "
            f"freeze {conditions['freeze']}, {record['kits']['count']} kits, "
            f"{len(record['lines'])} lines")
        if (conditions["split"], conditions["freeze"]) != ("sealed", FREEZE) or not record[
                "lines"] or rounds.content_problems(record):
            problems.append(f"{record['unit']}: not a sealed record of {FREEZE} with a line")
    good = _passes(out, f"exam record: {len(written)} sealed round records, kept",
                   problems) and good
    code, text = _step(root, "record", {"kits": str(kits), "work": str(work),
                                        "out": str(refused), "round": "2", "freeze": FREEZE,
                                        "repo": str(other)}, {})
    differs = f"exam: refused: src/ differs from the freeze {FREEZE}"
    kept = sorted(refused.rglob("round-*.json"))
    good = _holds(out, "the same runs against a tag whose commit changes the scorer; no record "
                  "kept", [differs] if code == 1 and not kept and differs in
                  text.splitlines() else text.splitlines()[-3:], differs) and good
    if _sealed_marks():  # until gen-3c
        # The job prints the class of an error alone, so this plant holds that a RoundError
        # stops the step; tests/unit/test_rounds.py holds the refusal's own words.
        printed: list[str] = []
        folder, stopped = _scratch() / "sealed-rounds-test-only", "exam: FAILED (RoundError)"
        code = job.record_round(root, "2", kits, work, folder, FREEZE, printed.append, repo)
        good = _holds(out, "the record step as the job calls it, on the kits of a test-only "
                      "family; no record kept", printed if code == 1 and not any(
                          folder.rglob("round-*.json")) else [], stopped) and good
    for path in written:
        target = state / job.ROUNDS / path.relative_to(records)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    code, text = _step(root, "kits", {"name": "sealed-1", "out": str(_scratch() / "again"),
                                      "freeze": FREEZE, "round": "3", "state": str(state),
                                      "masks": str(masks), "repo": str(repo)}, environ)
    second = (f"exam: refused: a sealed round of the freeze {FREEZE} exists "
              f"({len(written)} record{'' if len(written) == 1 else 's'})")
    good = _holds(out, "a second sealed exam of the freeze, on the records the job wrote "
                  "(acceptance)", [second] if code == 1 and second in text.splitlines()
                  and not (_scratch() / "again").exists() else text.splitlines()[-3:],
                  second) and good
    shutil.rmtree(state / job.ROUNDS, ignore_errors=True)
    for line in log.splitlines():
        out(f"  | {line}")
    secrets = job.secrets_of(root, "sealed-1", kits, environ, state)
    checked = job.log_lines(log, secrets, job.content_of(root, folders))
    return _passes(out, "the sealed round's log passes #47's content check, its mask "
                   "commands past it", [] if checked[-1] == "exam: ok" and job.MASK not in log
                   else checked) and good


def _log_plants(out: Out, log: str, secrets: dict, content, folders: list[Path]) -> bool:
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
        "a line of the seed": f"exam: ok {DEV}",
        "a mask command of the seed in the log file": f"{job.MASK}{DEV}",
        "a kit's seed": "exam: ok " + genkits.kit_seed(DEV + "\n", 5).replace("\n", ""),
        "the study ID": f"exam: {manifest['study']['id']}",
        "a canary of the kits": f"exam: {canary}",
        "a line of another form": "exam: 5 kits written (dev), the first is kit-005",
        "a mask of another string": job.MASK + "something-else",
    }
    good = True
    texts = [item for items in secrets.values() for item in items] + [
        manifest["id"], decision, kit_yaml, value, canary]
    lines = log.splitlines()
    for name, line in plants.items():
        found = job.log_problems("\n".join([*lines, line]), secrets, content)
        quiet = not any(text in problem for problem in found for text in texts if text)
        good = _holds(out, name, found if quiet else ["a problem line repeats it"],
                      f"line {len(lines) + 1} ") and good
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

    def checkout(**changes):
        def plant(item):
            steps(item)[0]["with"] = {**steps(item)[0]["with"], **changes}
        return plant

    def on_log_step(item):
        step(item, "exam log")["continue-on-error"] = True

    def container(item):
        item["jobs"]["exam"]["container"] = "ubuntu:24.04"

    def records_by_braces(item):
        step(item, "exam round")["run"] += 'mkdir -p "${RUNNER_TEMP}/rounds"\n'

    def masks_in_the_log(item):
        step(item, "exam kits")["run"] = step(item, "exam kits")["run"].replace(
            " --mask-fd 3", "")

    def step_env(name, value):
        def plant(item):
            step(item, "exam kits")["env"][name] = value
        return plant

    def workflow_env(item):
        item["env"] = {"BASH_ENV": "./notes.sh"}

    def working_directory(item):
        item["defaults"] = {"run": {"working-directory": "other"}}

    def another_pin(item):
        steps(item)[0]["uses"] = "actions/checkout@" + "1" * 40

    def upload_pin(item):
        steps(item)[-1]["uses"] = "actions/upload-artifact@" + "2" * 40

    def no_checkout(item):
        steps(item).pop(0)

    def second_checkout(item):
        steps(item).insert(1, dict(steps(item)[0]))

    def joined_exec(item):
        step(item, "exam kits")["run"] = step(item, "exam kits")["run"].replace(
            "exec 3>&1\n", "exec 3>&1 ")

    def line_end_before_tee(item):
        step(item, "exam round")["run"] = step(item, "exam round")["run"].replace(
            " 2>&1 | tee", "\n2>&1 | tee")

    def checkout_env(item):
        steps(item)[0]["env"] = {"GIT_DIR": "other"}

    for name, plant, words in (
            ("a second upload", second_upload, "the one upload is the last step"),
            ("an upload of the kits", upload_kits, "the one upload is the last step"),
            ("a key in the record step", key_in_record, "runs one of the scripts"),
            ("the kits copied into the records' folder", records_elsewhere,
             "named by RECORD_SCRIPT alone"),
            ("no record step", no_record_step, "one of each"),
            ("a checkout of another ref", checkout(ref="refs/pull/1/head"),
             "the checkout's `with`"),
            ("a checkout of a fork", checkout(repository="someone/fork"),
             "the checkout's `with`"),
            ("continue-on-error on the step of the log's check", on_log_step,
             "no continue-on-error"),
            ("a container for the job", container, "no container"),
            ("the records' folder written as ${RUNNER_TEMP}/rounds", records_by_braces,
             "RUN_SCRIPTS"),
            ("the mask commands into the log file", masks_in_the_log, "RUN_SCRIPTS"),
            ("BASH_ENV on the kits step", step_env("BASH_ENV", "./notes.sh"), "its `env` is"),
            ("PYTHONPATH on the kits step", step_env("PYTHONPATH", "other"), "its `env` is"),
            ("SPECFIRST_ROOT on the kits step (another index, other records)",
             step_env("SPECFIRST_ROOT", "other"), "its `env` is"),
            ("BASH_ENV in the workflow's env", workflow_env, "no env, no defaults"),
            ("defaults.run.working-directory", working_directory, "no env, no defaults"),
            ("the checkout pinned to another commit", another_pin, "not a reviewed pin"),
            ("the upload pinned to another commit", upload_pin, "not a reviewed pin"),
            ("a second checkout", second_checkout, "its steps are STEPS"),
            ("no checkout", no_checkout, "its steps are STEPS"),
            ("`exec 3>&1` joined to the next line (the masks into the log)", joined_exec,
             "character for character"),
            ("a line end before `2>&1 | tee` (the output past the log)",
             line_end_before_tee, "character for character"),
            ("an env on the checkout", checkout_env, "an action's step of the exam has no")):
        item = yaml.safe_load(yaml.safe_dump(flow))
        plant(item)
        good = _holds(out, name, workflow.problems(yaml.safe_dump(item, sort_keys=False)),
                      words) and good
    return good
