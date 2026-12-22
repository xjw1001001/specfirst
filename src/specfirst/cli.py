"""The `specfirst` command.

base-0 provides doctor, fetch, status and gate. real-1 adds kit, build and
check. std-1 adds catalog, house, compile, render and parse. real-2 adds
methods, and the results to build and check. real-3a adds the grids, their
mock shells and pages, and the trace of their cells. gen-1a adds gen, and
gen-2a its actions kit, kits and verify; issue #30 the action separate.
read-1a adds score. read-2a adds run (the reader harness) and ask (the
oracle). Issue #29 adds recompute (one standalone recomputation script per
analysis, ADR-021). Issue #31 adds view (the review page of a built kit,
ADR-022). read-2b adds unit (the hash of a unit, issue #46, ADR-031). site-1 adds
progress (the progress page from git only, issue #48, ADR-040). real-6 adds reproduce
(a reproduction kit built from its decisions and held to its reference ADaM, ADR-042).
The other
commands of PLAN.md section 12 (preview) arrive with the work packages that build them.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from specfirst import __version__, doctor, engines, fetch, gates, status
from specfirst.paths import build_dir, repo_root


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="specfirst", description=__doc__.splitlines()[0])
    parser.add_argument("--version", action="version", version=f"specfirst {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("doctor", help="compare the environment with the lock files")

    p_fetch = commands.add_parser(
        "fetch", help="clone the pinned sources into the ignored cache and verify them"
    )
    p_fetch.add_argument("--only", nargs="+", metavar="NAME", help="only these sources")
    p_fetch.add_argument("--verify", action="store_true", help="verify the cache, download nothing")
    p_fetch.add_argument("--ci", action="store_true",
                         help="skip, and name, every source with ci_fetchable: false "
                              "(the default when the environment says CI=true)")

    p_status = commands.add_parser(
        "status", help="print the handover file of every track, or the review list")
    p_status.add_argument(
        "--review", action="store_true",
        help="the review list from the data: provisional defaults and rules of the newest "
             "house version and the records of the kits nobody confirmed (ADR-030)")
    p_status.add_argument("--out", type=Path, metavar="FILE",
                          help="with --review: write the list to this file")

    p_progress = commands.add_parser(
        "progress", help="the progress page from git only: index.html and progress.json "
        "(issue #48, ADR-040)")
    p_progress.add_argument("--out", required=True, type=Path, help="the folder to write")
    p_progress.add_argument("--rev", default="HEAD", help="the commit to read (default HEAD)")
    p_progress.add_argument("--api", type=Path, default=None,
                            help="a folder of saved API answers (pulls.jsonl, issues.jsonl)")
    p_progress.add_argument("--built-at", default=None, metavar="YYYY-MM-DDTHH:MM:SSZ",
                            help="the time of the build, UTC (default: the commit's time)")
    engines.add_parser(commands)

    p_gate = commands.add_parser("gate", help="run the gate of a work package")
    p_gate.add_argument("wp", help="work package, for example base-0")
    p_gate.add_argument(
        "--clean", action="store_true", help="fail when the tree has uncommitted changes"
    )

    p_kit = commands.add_parser("kit", help="assemble a kit from the fetch cache, pin its "
                                "files, cut it for some outputs, or import a study's folder")
    p_kit.add_argument("action", choices=("assemble", "lock", "cut", "import"))
    p_kit.add_argument("kit", help="kit ID, for example cdiscpilot01; import: the folder with "
                                   "the study's documents and SDTM")
    p_kit.add_argument("--out", type=Path, metavar="KIT",
                       help="import: the new folder of the kit, outside every git work tree")
    p_kit.add_argument("--doc", action="append", default=[], metavar="ID=FILE",
                       help="import: a document of another name than protocol.* or sap.*, for "
                            "example --doc sap=docs/plan.pdf")
    p_kit.add_argument("--references", action="store_true",
                       help="lock: re-pin the reference records (the parsed grids of the "
                            "kit's reference outputs, by hash; issue #39) instead of the files")
    p_kit.add_argument("--reason", help="lock --references: why the pin moves, one line; it "
                                        "goes into the kit's change log")
    p_kit.add_argument("--outputs", nargs="+", default=[], metavar="ID",
                       help="cut: the outputs the cut takes; every component of a table or "
                       "none (issue #38)")

    p_build = commands.add_parser(
        "build", help="build a kit's resolved specs, ADaM datasets, results, grids and graph"
    )
    p_build.add_argument("kit", help="kit ID")
    p_build.add_argument(
        "--into", type=Path, help="assemble and build here, not in build/kits/<kit>"
    )
    p_build.add_argument("--decisions", type=Path, metavar="FILE",
                         help="an imported kit: the decision records to build (ADR-052)")
    p_build.add_argument("--allow-proposed", action="store_true",
                         help="build a kit whose records nobody confirmed (a catalog of "
                              "record version 2; ADR-030)")
    p_build.add_argument("--strict", action="store_true",
                         help="fail on a warning of the build: a planned arm of the stated "
                              "design with subjects in ADSL and none in an analysis set")

    p_methods = commands.add_parser(
        "methods", help="list the method registry and check standard/methods/registry.json"
    )
    p_methods.add_argument(
        "--write", action="store_true", help="rewrite registry.json from the YAML entries"
    )

    p_check = commands.add_parser(
        "check", help="compare a build with its references (P2): ADaM, trace, results, grids"
    )
    p_check.add_argument("kit", help="kit ID")
    p_check.add_argument("--build", type=Path, help="the build to check; default build/kits/<kit>")
    p_check.add_argument(
        "--twice", action="store_true", help="first build twice and compare the hashes (P1)"
    )
    p_check.add_argument("--allow-proposed", action="store_true",
                         help="with --twice: build a kit whose records nobody confirmed (a "
                              "catalog of record version 2; ADR-030)")
    p_check.add_argument(
        "--by-result", action="store_true",
        help="swap the compiled fragment of every catalog record into the reference and "
             "compare the ADaM (std-2a, ADR-025)")
    p_check.add_argument("--others", action="store_true",
                         help="with --by-result: also swap in every other value of a record")
    p_check.add_argument("--out", type=Path,
                         help="with --by-result: the report; default build/byresult/<kit>.json")

    p_rebuild = commands.add_parser(
        "rebuild", help="rebuild what an edit of a decision reaches and diff it, on a compiled "
                        "build (std-2b)")
    p_rebuild.add_argument("study", help="cdiscpilot01, sep01, or the folder of a generated kit")
    p_rebuild.add_argument("--edit", action="append", metavar="NAME",
                           help="a scripted edit of the study, or 'all' (repeatable)")
    p_rebuild.add_argument("--set", nargs=3, action="append", metavar=("ID", "UNIT", "VALUE"),
                           help="give a decision a value, as JSON; null takes it out")
    p_rebuild.add_argument("--decisions", type=Path, metavar="FILE",
                           help="decision records (JSON lines): each value replaces that "
                                "decision's")
    p_rebuild.add_argument("--diff", action="store_true",
                           help="write the diff of each edit to the --out folder")
    p_rebuild.add_argument("--full", action="store_true",
                           help="also build the edited vector in full and hold the rebuild to it")
    p_rebuild.add_argument("--out", type=Path, metavar="DIR",
                           help="the folder of the diffs; default build/rebuild/<study>")
    p_rebuild.add_argument("--random", type=int, default=0, metavar="N",
                           help="also N random edits of one to three decisions, seeded (std-3)")
    p_rebuild.add_argument("--seed", default="std-3", metavar="TEXT",
                           help="the seed of --random (default std-3)")
    p_rebuild.add_argument("--allow-proposed", action="store_true",
                           help="rebuild a vector that holds decisions nobody confirmed "
                                "(a catalog of record version 2; ADR-030)")
    p_rebuild.add_argument("--strict", action="store_true",
                           help="also fail on a predicted cell that did not change (the strict "
                                "reading of PLAN.md 13.4, ADR-028)")

    p_edit = commands.add_parser(
        "edit", help="the edit loop: change one decision, log it, rebuild, diff, and write "
                     "the page with the Decisions and Changes views (std-3)")
    p_edit.add_argument("study", help="cdiscpilot01, sep01, or the folder of a generated kit")
    p_edit.add_argument("--folder", type=Path, metavar="DIR",
                        help="the folder of the log, the diffs and the page; default "
                             "build/edit/<study>")
    p_edit.add_argument("--list", nargs="?", const="", default=None, metavar="ID",
                        help="print the vector in standard form; with an entry ID, its "
                             "alternatives")
    p_edit.add_argument("--set", nargs=3, metavar=("ID", "UNIT", "VALUE"),
                        help="give a decision a value, as JSON")
    p_edit.add_argument("--reason", help="why the decision changes: goes into the log")
    p_edit.add_argument("--show", action="store_true",
                        help="with --set: only show the old and the new statement")
    p_edit.add_argument("--full", action="store_true",
                        help="with --set: also build the edited vector in full, the referee "
                             "of the prediction")
    p_edit.add_argument("--statement",
                        help="with --set: the statement of a custom edit, in words, when no "
                             "catalog alternative fits")
    p_edit.add_argument("--fragment", type=Path, metavar="FILE",
                        help="with a custom edit: a hand-written fragment kept with its "
                             "proposal (not built)")
    p_edit.add_argument("--by", help="who makes the edit: goes into the log")
    p_edit.add_argument("--allow-proposed", action="store_true",
                        help="build a vector that holds decisions nobody confirmed (a "
                             "catalog of record version 2; ADR-030)")
    p_edit.add_argument("--time", help="the time of the log line (default: the clock, UTC); "
                                       "a scripted demo fixes it")
    p_edit.add_argument("--page", action="store_true",
                        help="write the page again from the files of the folder")

    p_recompute = commands.add_parser(
        "recompute", help="write one standalone recomputation script per analysis of the "
                          "reporting events in scope of a built kit (the others are named as "
                          "left out), run them sealed and compare with the ARD (issue #29)")
    p_recompute.add_argument("kit", help="kit ID")
    p_recompute.add_argument("--build", type=Path,
                             help="the build to recompute; default build/kits/<kit>")
    p_recompute.add_argument("--export", type=Path, metavar="DIR",
                             help="also copy the bundle to DIR/recompute-<kit>")

    p_reproduce = commands.add_parser(
        "reproduce", help="build a reproduction kit's ADaM from its decisions and hold it to "
                          "the reference, dataset by dataset and variable by variable "
                          "(real-6, ADR-042)")
    p_reproduce.add_argument("kit", help="kit ID (tier D)")

    p_view = commands.add_parser(
        "view", help="write the review page of a built kit: the calculation first, a panel "
                     "per number, the study decision sheet (issue #31)")
    p_view.add_argument("kit", help="kit ID")
    p_view.add_argument("--build", type=Path, help="the build; default build/kits/<kit>")
    p_view.add_argument("--p4", type=Path, metavar="FILE",
                        help="a P4 matrix (specfirst gen separate) for the classes of decisions")

    p_catalog = commands.add_parser("catalog", help="check the decision catalog")
    p_catalog.add_argument("--sources", action="store_true",
                           help="check the cited public sources on the fetch cache")
    p_catalog.add_argument("--roundtrip", action="store_true",
                           help="check decisions to statements to decisions")
    p_catalog.add_argument("--yamaa", action="store_true",
                           help="compile every alternative and run yamaa check")
    p_catalog.add_argument("--run", action="store_true",
                           help="compile every alternative and build ADaM on the tiny study")
    p_catalog.add_argument("--tables", action="store_true",
                           help="compile every alternative and check ARS files and layouts")
    p_catalog.add_argument("--overview", metavar="FILE",
                           help="write one readable page of the whole catalog and stop")
    _pair_arguments(p_catalog)

    p_house = commands.add_parser("house", help="check the house standard")
    p_house.add_argument("--write", action="store_true",
                         help="render STANDARD.md from the catalog and the house")
    _pair_arguments(p_house)

    p_compile = commands.add_parser(
        "compile", help="compile decision records into yamaa, ARS and layout files"
    )
    p_compile.add_argument("--decisions", required=True, help="decisions.jsonl")
    p_compile.add_argument("--out", required=True, help="output folder")
    p_compile.add_argument("--defaults", action="store_true",
                           help="take the house default for every decision the file leaves out")
    p_compile.add_argument("--sdtm", default="../sdtm",
                           help="where the ADaM specs read SDTM, relative to <out>/adam")
    p_compile.add_argument("--adam", default=".",
                           help="where the ADaM specs write ADaM, relative to <out>/adam")
    p_compile.add_argument("--sdtm-columns", metavar="DIR",
                           help="an SDTM folder (<stem>.parquet): what derives from a "
                                "variable it lacks that SDTMIG does not require is left out, "
                                "with the rows that read it (ADR-014, issue #64)")
    p_compile.add_argument("--allow-proposed", action="store_true",
                           help="compile decisions nobody confirmed (a catalog of record "
                                "version 2) and list them in compile.json (ADR-030)")
    _pair_arguments(p_compile)

    p_render = commands.add_parser(
        "render", help="render decision records as a standard-form document"
    )
    p_render.add_argument("--decisions", required=True, help="decisions.jsonl")
    p_render.add_argument("--doc", required=True, help="document ID, for example sap")
    p_render.add_argument("--title", default="Standard form")
    p_render.add_argument("--out", required=True, help="the Markdown file to write")
    _pair_arguments(p_render, house=False)

    p_parse = commands.add_parser(
        "parse", help="read a standard-form document back into decision records"
    )
    p_parse.add_argument("document", help="a standard-form Markdown file")
    p_parse.add_argument("--out", required=True, help="decisions.jsonl to write")
    _pair_arguments(p_parse, house=False)

    p_gen = commands.add_parser(
        "gen", add_help=False,
        help="generate a study or a kit: `gen design|study|check|kit|kits|verify|separate` "
             "(see `gen --help`)")
    p_gen.add_argument("rest", nargs=argparse.REMAINDER)

    p_score = commands.add_parser(
        "score", add_help=False,
        help="score decisions: `score hand`, `score defects`, `score pilot` (see `score --help`)")
    p_score.add_argument("rest", nargs=argparse.REMAINDER)

    p_run = commands.add_parser(
        "run", add_help=False,
        help="the reader harness: `run task|arm|probe|check|score|skills|validate` "
             "(see `run --help`)")
    p_run.add_argument("rest", nargs=argparse.REMAINDER)

    p_ask = commands.add_parser(
        "ask", add_help=False,
        help='ask about one decision: `ask "<question>" --decision ID --run RUN --task TASK`')
    p_ask.add_argument("rest", nargs=argparse.REMAINDER)

    p_unit = commands.add_parser(
        "unit", add_help=False,
        help="the hash of a unit: `unit hash UNIT|core|machine|all`, `unit current RUN`, "
             "`unit pair RUN RUN --unit UNIT` (see `unit --help`)")
    p_unit.add_argument("rest", nargs=argparse.REMAINDER)

    p_pushcheck = commands.add_parser(
        "pushcheck", add_help=False,
        help="scan what a push sends for host paths, secrets and data files: "
             "`pushcheck hook|commits|tree|files|folder|ci` (see `pushcheck --help`)")
    p_pushcheck.add_argument("rest", nargs=argparse.REMAINDER)

    p_round = commands.add_parser(
        "round", add_help=False,
        help="the round record, counts only, written once: `round record --unit U --round N "
             "--runs DIR...`, `round check`, `round show FILE...` (see `round --help`)")
    p_round.add_argument("rest", nargs=argparse.REMAINDER)

    p_exam = commands.add_parser(
        "exam", add_help=False,
        help="the seeds of the exam, encrypted, and its job: `exam check|keygen|recipient|"
             "encrypt|kits|round|record|log|workflow` (issue #57; see `exam --help`)")
    p_exam.add_argument("rest", nargs=argparse.REMAINDER)
    return parser


def _pair_arguments(parser: argparse.ArgumentParser, house: bool = True) -> None:
    """--catalog and --house: the version labels to load (ADR-020)."""
    from specfirst.compile import versions

    parser.add_argument("--catalog", metavar="LABEL",
                        help="the catalog version, catalog@<n>; default "
                             f"{versions.DEFAULT_CATALOG}")
    if house:
        parser.add_argument("--house", metavar="LABEL",
                            help=f"the house version, <house>@<n>; default "
                                 f"{versions.DEFAULT_HOUSE}")


def _pair(root: Path, args: argparse.Namespace):
    """The catalog and the house the arguments name; a house that does not fit is refused."""
    from specfirst.compile import house

    return house.load_pair(root, getattr(args, "catalog", None), getattr(args, "house", None))


def _read_jsonl(path: str) -> list[dict]:
    with open(path, encoding="ascii") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _catalog(root: Path, args: argparse.Namespace) -> int:
    from specfirst.compile import gate, overview

    pair = (args.catalog, args.house)
    if args.overview:
        text = overview.render(*_pair(root, args))
        Path(args.overview).write_text(text, encoding="ascii", newline="\n")
        print(f"wrote {args.overview}")
        return 0
    selected = [check for flag, check in (
        (args.sources, gate.sources_check), (args.roundtrip, gate.roundtrip_check),
        (args.yamaa, gate.yamaa_check), (args.run, gate.run_check),
        (args.tables, gate.tables_check)) if flag]
    passed = [check(root, print, pair) for check in (selected or [gate.catalog_check])]
    return 0 if all(passed) else 1


def _house(root: Path, args: argparse.Namespace) -> int:
    from specfirst.compile import gate, house, versions

    pair = (args.catalog, args.house)
    if args.write:
        known, standard = _pair(root, args)
        listed = versions.load(root).get(standard.label)
        if listed is None or listed.status == "frozen":
            print(f"{standard.label} is frozen or not listed in {versions.VERSIONS}: its "
                  "STANDARD.md is not written (ADR-020)")
            return 1
        text = house.standards_document(known, standard)
        path = standard.directory / str(standard.raw["document"])
        path.write_text(text, encoding="ascii", newline="\n")
        print(f"wrote {path}")
    return 0 if gate.house_check(root, print, pair) else 1


def _kit_import(root: Path, args: argparse.Namespace) -> int:
    from specfirst.importing import folder

    documents = dict(item.partition("=")[::2] for item in args.doc)
    if args.out is None or "" in documents.values() or len(documents) < len(args.doc):
        print("kit import: give --out KIT, a new folder, and each document once as --doc "
              "ID=FILE")
        return 2
    if args.outputs or args.references or args.reason is not None:
        print("kit import: takes --out and --doc only")
        return 2
    return folder.run(root, Path(args.kit), args.out, documents)


def _compile(root: Path, args: argparse.Namespace) -> int:
    from specfirst import importing
    from specfirst.compile import arstext, compiler, house
    from specfirst.compile.records import split

    kit = importing.around(args.sdtm_columns) if args.sdtm_columns else None
    if kit is not None and importing.refused_change(kit):
        print(f"cannot compile: {importing.refused_change(kit)}")
        return 1
    known, standard = _pair(root, args)
    records = _read_jsonl(args.decisions)
    if args.defaults:
        have = {(record.get("id"), record.get("unit")) for record in records}
        # Records of version 1 carry their text into the ARS (ADR-024, decision 3): a
        # default is read back from the house's standards document, with its citation.
        found = house.default_records(known, standard) \
            if split(known.record_schema) else house.defaults(known, standard)
        records += [r for r in found if (r["id"], r["unit"]) not in have]
    out = Path(args.out).resolve()
    reference = compiler.relative_reference(standard.directory, out / "adam")
    try:
        # The columns of the study's SDTM, when given (BACKLOG i25.sdtm-columns).
        options = ({} if args.sdtm_columns is None
                   else {"sdtm": compiler.sdtm_columns(Path(args.sdtm_columns))})
        compiled = compiler.compile_decisions(known, standard, records, reference,
                                              sdtm_dir=args.sdtm, adam_dir=args.adam,
                                              allow_proposed=args.allow_proposed, **options)
    except compiler.CompileError as error:
        for problem in error.problems:
            print(f"cannot compile: {problem}")
        return 1
    compiler.bind_tables(known, standard, records, compiled, reference,
                         sdtm_dir=args.sdtm, adam_dir=args.adam, **options)
    arstext.annotate(known, standard, records, compiled)
    compiled.write(out)
    print(f"compiled {len(records)} decisions into {len(compiled.files) + 1} files in {out}")
    for line in compiled.warnings:
        print(f"warning: {line}")
    if compiled.unconfirmed:
        print(f"unconfirmed ({len(compiled.unconfirmed)}): "
              + ", ".join(item["id"] for item in compiled.unconfirmed))
    return 0


def _render(root: Path, args: argparse.Namespace) -> int:
    from specfirst.compile import catalog, standard_form

    form = standard_form.StandardForm(catalog.load(catalog.default_dir(root, args.catalog)))
    records = [record for record in _read_jsonl(args.decisions) if record.get("value")]
    try:
        text = form.render_document(args.doc, args.title, records)
    except standard_form.StandardFormError as error:
        print(f"cannot render: {error}")
        return 1
    Path(args.out).write_text(text, encoding="ascii", newline="\n")
    print(f"rendered {len(records)} decisions into {args.out}")
    return 0


def _parse(root: Path, args: argparse.Namespace) -> int:
    from specfirst.compile import catalog, standard_form
    from specfirst.compile.house import DOCUMENT_ID

    loaded = catalog.load(catalog.default_dir(root, args.catalog))
    form = standard_form.StandardForm(loaded)
    text = Path(args.document).read_text(encoding="ascii")
    try:
        doc, parsed, cases, _ = form.parse_full(text)
    except standard_form.StandardFormError as error:
        print(f"cannot parse: {error}")
        return 1
    if cases:
        print(f"left out: {len(cases)} decisions by design (they need the design's features)")
    status_class = ("default", "house_default") if doc == DOCUMENT_ID else \
        ("stated", "document_rule")
    with open(args.out, "w", encoding="ascii", newline="\n") as handle:
        for item in parsed:
            record = standard_form.decision_record(item, doc, *status_class,
                                                   schema=loaded.record_schema)
            handle.write(json.dumps(record, sort_keys=True) + "\n")
    print(f"parsed {len(parsed)} decisions of the document '{doc}' into {args.out}")
    return 0


def _heavy(root: Path, job: str, name: str, writes: Path, run: Callable[[], int]) -> int:
    """Run a heavy job: under the heavy-job lock, and only above its floor (issue #54).

    A caller that already holds the lock (`flock /run/lock/specfirst-heavy.lock ...`)
    is seen and the lock is not taken twice. A job that is refused starts nothing.
    """
    import tempfile

    from specfirst import resources

    places = [("the build path", writes), ("the temporary folder", Path(tempfile.gettempdir()))]
    try:
        with resources.heavy(f"{job} {name}", checkout=root.name, floor_of=job):
            for line in resources.require(job, places):
                print(f"resources: {line}")
            sys.stdout.flush()
            return run()
    except resources.Refused as error:
        print(error)
        return resources.REFUSED


def main(argv: Sequence[str] | None = None) -> int:
    from specfirst import importing

    given = list(sys.argv[1:] if argv is None else argv)
    refused = importing.refused_words(given)
    if refused:
        print(f"refused: {refused}")
        return 2
    if given and given[0] == "unit":
        from specfirst.harness import units as harness_units

        return harness_units.main(repo_root(), given[1:])
    if given and given[0] in ("run", "ask"):
        # The rest goes to the harness as it is: the REMAINDER of a subparser drops a
        # rest that starts with an option (`ask --run RUN "<question>"`).
        from specfirst.harness import command as harness_command

        if given[0] == "ask":
            return harness_command.ask_main(repo_root(), given[1:])
        return harness_command.main(repo_root(), given[1:])
    if given and given[0] == "pushcheck":
        from specfirst import pushcheck

        return pushcheck.main(given[1:])
    if given and given[0] == "round":
        from specfirst.score import rounds

        return rounds.main(repo_root(), given[1:])
    if given and given[0] == "exam":
        from specfirst.exam import command as exam_command

        return exam_command.main(repo_root(), given[1:])
    args = build_parser().parse_args(given)
    root = repo_root()
    named = f"kit {args.action}" if args.command == "kit" else args.command
    refused = importing.refused_values(named, vars(args))
    if refused:
        print(f"refused: {refused}")
        return 2
    if args.command == "doctor":
        return doctor.run(root)
    if args.command == "fetch":
        return fetch.run(root, only=args.only, verify_only=args.verify,
                         ci=True if args.ci else None)
    if args.command == "status":
        if args.review:
            from specfirst.compile import reviewlist

            return reviewlist.run(root, target=args.out)
        return status.run(root)
    if args.command == "progress":
        from specfirst import progress

        return progress.main(root, args.out, rev=args.rev, api=args.api,
                             built_at=args.built_at)
    if args.command == "engines":
        return engines.command(root, args)
    if args.command == "gate":
        if args.wp not in gates.GATES:
            return gates.run_gate(root, args.wp, require_clean=args.clean)
        return _heavy(root, "gate", args.wp, build_dir(root),
                      lambda: gates.run_gate(root, args.wp, require_clean=args.clean))
    if args.command == "kit":
        from specfirst import kit

        if (args.out or args.doc) and args.action != "import":
            print(f"kit {args.action}: --out and --doc are options of `kit import` only")
            return 2
        if args.action == "import":
            return _kit_import(root, args)
        if args.outputs and args.action != "cut":
            print(f"kit {args.action}: --outputs is an option of `kit cut` only")
            return 2
        if (args.references or args.reason is not None) and args.action != "lock":
            print(f"kit {args.action}: --references and --reason are options of `kit lock` "
                  "only")
            return 2
        if args.reason is not None and not args.references:
            print("kit lock: --reason goes with --references (why the reference records are "
                  "re-pinned); `kit lock` alone takes no reason")
            return 2
        if args.action == "assemble":
            return kit.run_assemble(root, args.kit)
        if args.action == "cut":
            return kit.run_cut(root, args.kit, args.outputs)
        if args.references:
            from specfirst.machine import references

            try:
                moved = references.lock(root, args.kit, args.reason or "")
            except (references.ReferencesError, kit.KitError) as error:
                print(f"kit {args.kit}: {error}")
                return 1
            for line in moved:
                print(f"kit {args.kit}: {line}")
            print(f"kit {args.kit}: reference records rewritten from a parse of the fetch "
                  f"cache; {len(moved)} changed" + (
                      "; a changed grid needs a new sign-off" if moved else ""))
            return 0
        changed = kit.lock(root, args.kit)
        print(f"kit {args.kit}: SHA-256 rewritten from the fetch cache; {len(changed)} changed")
        return 0
    if args.command == "methods":
        from specfirst.machine import registry

        return registry.run(root, write=args.write)
    if args.command == "build":
        from specfirst.machine import build

        if importing.manifest_of(args.kit) is not None:
            from specfirst.importing import build as imported

            wrong = (imported.wrong_use(Path(args.kit), args.decisions, args.into)
                     or ("--strict is no option for an imported kit" if args.strict else None))
            if wrong:
                print(f"build: {wrong}")
                return 2
            return _heavy(root, "build", Path(args.kit).name, args.into,
                          lambda: imported.run(root, Path(args.kit), args.decisions, args.into,
                                               args.allow_proposed))
        if args.decisions:
            print("build: --decisions is an option for an imported kit; the records of a kit "
                  "of the repository are its own")
            return 2
        return _heavy(root, "build", args.kit, args.into or build_dir(root),
                      lambda: build.build(root, args.kit, into=args.into,
                                          allow_proposed=args.allow_proposed,
                                          strict=args.strict))
    if args.command == "check":
        if args.by_result:
            from specfirst.machine import byresult

            return byresult.run(root, args.kit, args.others, args.out)
        from specfirst.machine import build

        return build.check(root, args.kit, folder=args.build, twice=args.twice,
                           allow_proposed=args.allow_proposed)
    if args.command == "rebuild":
        from specfirst.edit import rebuild

        return rebuild.main(root, args.study, args.edit, args.set, args.decisions, args.diff,
                            args.full, args.out, random_edits=args.random, seed=args.seed,
                            strict=args.strict, allow_proposed=args.allow_proposed)
    if args.command == "edit":
        from specfirst.edit import loop

        return loop.main(root, args.study, args.folder, args.set, args.reason, args.statement,
                         args.fragment, args.full, args.show,
                         args.list or None, args.list is not None, args.page, args.time,
                         args.by, allow_proposed=args.allow_proposed)
    if args.command == "recompute":
        from specfirst.recompute import run as recompute

        return recompute.main(root, args.kit, args.build, args.export)
    if args.command == "reproduce":
        from specfirst import reproduce

        return _heavy(root, "build", args.kit, build_dir(root),
                      lambda: reproduce.run(root, args.kit))
    if args.command == "view":
        from specfirst.viewer import command as view

        return view.main(root, args.kit, args.build, args.p4)
    if args.command == "gen":
        from specfirst.gen import command

        return command.main(root, args.rest)
    if args.command == "score":
        from specfirst.score import command as score_command

        return score_command.main(root, args.rest)
    handlers = {"catalog": _catalog, "house": _house, "compile": _compile,
                "render": _render, "parse": _parse}
    from specfirst.compile.catalog import CatalogError
    from specfirst.compile.house import HouseError
    from specfirst.compile.versions import VersionError

    try:
        return handlers[args.command](root, args)
    except (CatalogError, HouseError, VersionError) as error:
        print(f"cannot load the catalog and the house: {error}")
        return 1
