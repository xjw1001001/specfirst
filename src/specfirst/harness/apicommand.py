"""`specfirst run api|round|replay|workflow`: the reader through the public API
(issues #41 and #53; docs/decisions/ADR-037.md).

    specfirst run api KIT [--cache DIR] [--live] [--repeat N] [--fallback free_text]
                  [--stage] [--condition] [--tasks DIR] [--runs DIR] [--score]
    specfirst run round NAME (--kits DIR | --gate-kits "N ...") [--cache DIR]
                  [--live --cap USD] [--stop] [--fallback free_text] [--repeat N]
                  [--repeats N] [--conditions notes,catalog] [--keep] [--stage]
                  [--condition] [--tasks DIR] [--runs DIR]
    specfirst run replay [--store DIR]
    specfirst run workflow

Without `--live` a run is a replay: the cache only, and a miss is a failure. `--live`
calls the API with the key in ANTHROPIC_API_KEY; a live round needs `--cap`. The cache
is `--cache`, SPECFIRST_API_CACHE, or the store of the repository,
src/specfirst/harness/replies, which takes the answers on train kits and on kits of
the gate seed only. `--gate-kits` writes those kits itself, without R. `--keep` copies
the round's ledger into the cache's `rounds/`, and refuses a name kept there before the
round starts; `replay` gives every kept round's outputs again; `workflow` holds
.github/workflows/reader.yml to its rules.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from specfirst import importing
from specfirst.harness import api, ledger, workflow
from specfirst.harness import task as tasks

COMMANDS = ("api", "round", "replay", "workflow")
STORE = Path(__file__).resolve().parent / "replies"
CACHE_VARIABLE = "SPECFIRST_API_CACHE"


def add(commands: argparse._SubParsersAction) -> None:
    """The parsers of the four commands."""
    p_api = commands.add_parser("api", help="run the API reader on a kit (replay; --live calls)")
    p_api.add_argument("kit", help="a kit folder")
    p_api.add_argument("--score", action="store_true", help="score the run on its kit")
    p_api.add_argument(importing.FLAG, action="store_true", help=importing.FLAG_HELP)
    p_round = commands.add_parser("round", help="a round of API runs and its cost ledger")
    p_round.add_argument("name", help="the name of the round")
    p_round.add_argument("--kits", help="a folder of kit folders")
    p_round.add_argument("--gate-kits", help='kits of the gate seed by number: "1 2 3"')
    p_round.add_argument("--cap", type=float, help="the cap of the round in US dollars")
    p_round.add_argument("--stop", action="store_true",
                         help="stop the round at its first failed run")
    p_round.add_argument("--keep", action="store_true",
                         help="copy the ledger into the cache's rounds/")
    p_round.add_argument("--repeats", type=int, default=1,
                         help="fresh repeats of each kit and condition, from --repeat on")
    p_round.add_argument("--conditions",
                         help="conditions, comma-separated (default: --condition)")
    for sub in (p_api, p_round):
        sub.add_argument("--cache", help=f"the cache of answers ({CACHE_VARIABLE})")
        sub.add_argument("--live", action="store_true", help="call the API on a cache miss")
        sub.add_argument("--repeat", type=int, default=0, help="the number of a fresh repeat")
        sub.add_argument("--fallback", choices=api.FALLBACKS, default="none")
        sub.add_argument("--stage", choices=tasks.STAGES, default="C")
        sub.add_argument("--condition", choices=tasks.CONDITIONS, default="notes")
        sub.add_argument("--tasks", help="the folder of task folders (SPECFIRST_TASKS)")
        sub.add_argument("--runs", help="the folder of run folders (SPECFIRST_RUNS)")
    p_replay = commands.add_parser("replay", help="the kept rounds again from the cache")
    p_replay.add_argument("--store", help="the store (default: src/specfirst/harness/replies)")
    commands.add_parser("workflow", help="the rules of .github/workflows/reader.yml")


def _folder(given: str | None, variable: str) -> Path:
    named = given or os.environ.get(variable)
    if not named:
        raise SystemExit(f"specfirst run: give the folder (--{variable.split('_')[1].lower()} "
                         f"or {variable}); it lies outside every checkout")
    return Path(named)


def gate_kits(root: Path, numbers: list[int], folder: Path) -> list[Path]:
    """Write kits of the gate seed, without R: what a reader gets of a kit is the same."""
    from specfirst.gen import gate2
    from specfirst.gen import kits as genkits

    found: list[Path] = []
    for number in numbers:
        if not 1 <= number <= gate2.COUNT:
            raise SystemExit(f"specfirst run: the gate seed has the kits 1 to {gate2.COUNT}, "
                             f"not {number}")
        out = folder / f"kit-{number:03d}"
        if not (out / genkits.MANIFEST).is_file():
            genkits.generate(root, genkits.kit_seed(gate2.SEED, number), out,
                             genkits.split_of(number), with_r=False, number=number)
        found.append(out)
    return found


def main(root: Path, args: argparse.Namespace) -> int:
    if args.what == "workflow":
        found = workflow.check(root)
        print("\n".join(found) if found else f"{workflow.PATH}: no secret outside the live "
              f"step of the environment {workflow.ENVIRONMENT}, every action pinned")
        return 1 if found else 0
    if args.what == "replay":
        found, good = ledger.replay_store(root, Path(args.store) if args.store else STORE)
        print("\n".join(found))
        return 0 if good else 1
    tasks_dir = _folder(args.tasks, "SPECFIRST_TASKS")
    runs_dir = _folder(args.runs, "SPECFIRST_RUNS")
    cache = api.Cache(Path(args.cache or os.environ.get(CACHE_VARIABLE) or STORE))
    mode = "live" if args.live else "replay"
    try:
        if args.what == "api":
            made = api.run(root, Path(args.kit), tasks_dir, runs_dir, cache, mode, args.stage,
                           args.condition, repeat=args.repeat,
                           policy=api.Policy(args.fallback),
                           allow_imported=args.allow_imported)
            print("\n".join(api.lines(made)))
            if args.score:
                print("\n".join(api.score(root, Path(args.kit), made.folder)))
            return 0 if made.passed else 1
        if bool(args.kits) == bool(args.gate_kits):
            print("give one of --kits and --gate-kits")
            return 2
        named = ledger.name_problem(args.name)
        if named:
            print(f"refused: {named}")
            return 2
        if args.keep and ledger.kept_path(cache.folder, args.name).exists():
            print(f"refused: {ledger.kept_path(cache.folder, args.name)}: a kept round is "
                  "never written again; give the round a new name")
            return 2
        conditions = ([item.strip() for item in args.conditions.split(",") if item.strip()]
                      if args.conditions else [args.condition])
        unknown = [item for item in conditions if item not in tasks.CONDITIONS]
        if unknown:
            print(f"refused: a condition is one of {', '.join(tasks.CONDITIONS)}, not "
                  f"{', '.join(unknown)}")
            return 2
        if args.repeats < 1 or args.repeat < 0:
            print(f"refused: a round has one repeat or more, numbered from 0 or more, not "
                  f"{args.repeats} from {args.repeat}")
            return 2
        if args.gate_kits:
            kit_dirs = gate_kits(root, [int(n) for n in args.gate_kits.replace(",", " ").split()],
                                 runs_dir / f"{args.name}.kits")
        else:
            kit_dirs = sorted(path for path in Path(args.kits).iterdir()
                              if (path / "kit.yaml").is_file())
        if not kit_dirs:
            print("no kit")
            return 2
        book, made = ledger.run_round(root, kit_dirs, tasks_dir, runs_dir, cache, args.name,
                                      mode, args.cap, api.Policy(args.fallback, args.stop),
                                      stage=args.stage, repeat=args.repeat,
                                      conditions=conditions, repeats=args.repeats)
    except (api.ApiError, ledger.LedgerError) as error:
        print(f"refused: {error}")
        return 2
    for run in made:
        print("\n".join(api.lines(run)))
    print("\n".join(ledger.lines(book)))
    found = ledger.problems(book, [run.record for run in made])
    print("\n".join(f"problem: {line}" for line in found) if found
          else "the sums of the ledger are the sums of the run records")
    if args.keep:
        try:
            print(f"kept: {ledger.keep(book, cache.folder, kit_dirs)}")
        except ledger.LedgerError as error:
            print(f"not kept: {error}")
            return 1
    return 1 if found or book["failed"] or book["not_started"] else 0
