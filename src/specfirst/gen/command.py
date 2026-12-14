"""`specfirst gen`: sample a design, generate a study, check a study; write and verify kits.

    specfirst gen design --seed S --out design.yaml
    specfirst gen study --design design.yaml --seed S --out DIR
    specfirst gen check DIR
    specfirst gen kit --seed S --out DIR [--split train] [--number N]
    specfirst gen kits --seed S --count N --out DIR [--first K]
    specfirst gen verify DIR [--no-mutation]
    specfirst gen seen [check|add ...]       (the seen list; issue #37, ADR-041)
    specfirst gen natural requests|propose|readback-requests|readback|status ...
    specfirst gen natural requests|propose --family m1|m2 [--part I/N] ...
    specfirst gen natural stand-in|readback-requests|readback|status --templates ...
    specfirst gen separate sep01|cdiscpilot01 [--vector house|own] [--full]
                           [--write-records] [--check FILE]

`gen kit` writes one kit of the slice "adverse event summary first" (data,
decisions, gold on the visible data and on the twin) when it has the
properties P1 to P4. `gen kits` writes the kits K to K + N - 1 of the set of
a seed, in folders kit-001, kit-002, ...; the number of a kit gives its
split and its scenario. `gen verify` decides the properties of a written
kit again from its files. `gen natural` is the loop of the natural form
(PLAN.md section 6.6, docs/decisions/ADR-009.md): it writes the request a
rewriter or a verifier gets, and stores and checks what they write back.
With `--family` or `--templates` it works on the statement templates of the
catalog, one phrasing family at a time (gen-3b, docs/decisions/ADR-049.md):
a kit of any seed renders the accepted rewrite with its own values. A model
writes m1 and m2; `stand-in` writes the test-only stand-in of the held-out
family from the catalog's phrasings, and no model writes it.
`gen separate` is P4 by class on a reference study (issue #30,
docs/decisions/ADR-019.md): the test study SEP01 or the pilot's SDTM. On the
pilot, `--vector own` is the identifiability matrix of std-2d
(docs/decisions/ADR-027.md): the pilot's own vector over the kit's pair,
every other value rebuilt from gold (`--full`: built in full), and the
pilot's records held to it (`--write-records` writes their `separation` and
`identifiable`).

A seed is a text. `--seed-file` reads it from a file instead of the command
line; such a file must lie outside every checkout, because the seeds of dev,
test and sealed kits are secrets (PLAN.md sections 6.7 and 8). The seed is
then the whole content of the file, a line end included, so that
`seed_sha256` of the manifest is what `sha256sum` says of the seed file.
The gate seeds are development seeds and are in `specfirst.gen.gate`. A seed
file kits/seeds/<name>.age is the exception: encrypted to the key of the exam,
it is committed, and opens only where SPECFIRST_SEED_KEY holds that key (issue
#57, specfirst.exam.seeds).
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from specfirst.compile import catalog as catalogs
from specfirst.gen import design as designs
from specfirst.gen import pgfix, present, sdtm, study

ARCHETYPES = {pgfix.ARCHETYPE: pgfix.sample}


class SeedError(ValueError):
    """The seed cannot be taken as given."""


def outside_checkouts(path: Path, root: Path | None = None) -> None:
    """Raise SeedError when `path` lies inside `root` or inside any checkout."""
    path = Path(path).expanduser().resolve()
    inside = [root.resolve()] if root is not None and root.resolve() in (
        path, *path.parents) else []
    # Another worktree or clone is a checkout as well: its mark is an entry `.git`.
    inside += [folder for folder in path.parents if (folder / ".git").exists()]
    if inside:
        raise SeedError(f"{path} is inside the checkout {inside[0]}; a seed file stays outside "
                        "every repository (PLAN.md section 6.7)")


def read_seed(root: Path, seed: str | None, seed_file: str | None) -> str:
    """The seed text: from the command line, or the content of a file outside every checkout.

    The content is taken byte for byte: the SHA-256 that a manifest gives
    for the seed is the SHA-256 of the seed file (PLAN.md section 6.7). A file
    kits/seeds/<name>.age of the checkout is a seed encrypted to the key of the
    exam (issue #57, ADR-041): it is decrypted in memory with the key in
    SPECFIRST_SEED_KEY and held to the SHA-256 of kits/seeds/seeds.yaml.
    """
    if (seed is None) == (seed_file is None):
        raise SeedError("give exactly one of --seed and --seed-file")
    if seed is not None:
        return seed
    path = Path(seed_file).expanduser().resolve()
    if path.suffix == ".age":
        from specfirst.exam import seeds

        try:
            return seeds.open_seed(root, seeds.name_of_file(root, path))
        except (seeds.SealError, OSError) as error:
            raise SeedError(str(error)) from error
    outside_checkouts(path, root)
    try:
        text = path.read_bytes().decode("ascii")
    except UnicodeDecodeError as error:
        raise SeedError(f"{path} is not ASCII text") from error
    if not text.strip():
        raise SeedError(f"{path} is empty")
    return text


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="specfirst gen", description=__doc__.splitlines()[0])
    actions = parser.add_subparsers(dest="action", required=True)
    p_design = actions.add_parser("design", help="sample a design of an archetype")
    p_design.add_argument("--archetype", default=pgfix.ARCHETYPE, choices=sorted(ARCHETYPES))
    p_design.add_argument("--out", required=True, help="the design.yaml to write")
    p_study = actions.add_parser("study", help="generate visible data, twin and probes.jsonl")
    p_study.add_argument("--design", required=True, help="a design.yaml")
    p_study.add_argument("--out", required=True, help="the study folder to write")
    p_study.add_argument("--domains", nargs="+", metavar="DOMAIN",
                         help=f"limit the SDTM to these domains; default: "
                              f"{' '.join(sdtm.SLICE_DOMAINS)}")
    p_kit = actions.add_parser("kit", help="write one kit: data, decisions, gold, twin")
    p_kit.add_argument("--out", required=True, help="the kit folder to write; must be empty")
    p_kit.add_argument("--split", default="train", choices=("train", "dev", "test", "sealed"))
    p_kit.add_argument("--number", type=int,
                       help="the number of the kit in a set: it gives the scenario")
    p_kit.add_argument("--documents", choices=("full", "standard", "ask"),
                       help="the tier of the documents; default: by --number, or the seed")
    p_kits = actions.add_parser("kits", help="write kits of the set of a seed")
    p_kits.add_argument("--out", required=True, help="the folder of the set")
    p_kits.add_argument("--count", type=int, required=True, help="how many kits")
    p_kits.add_argument("--first", type=int, default=1, help="the number of the first kit")
    for sub in (p_design, p_study, p_kit, p_kits):
        sub.add_argument("--seed", help="the seed, as text")
        sub.add_argument("--seed-file", help="a file outside the checkout that holds the seed")
    p_seen = actions.add_parser("seen", help="the seen list kits/seen.yaml: check it, or mark "
                                "a dev or test kit seen for a unit (issue #37, ADR-041)")
    p_seen.add_argument("step", nargs="?", default="check", choices=("check", "add"))
    p_seen.add_argument("--kit", help="add: the kit folder (outside every checkout)")
    p_seen.add_argument("--unit", help="add: the unit whose failure was read")
    p_seen.add_argument("--by", choices=("person", "improver"), help="add: who read it")
    p_seen.add_argument("--read", choices=("transcript", "records", "failures"),
                        help="add: what was read beyond the aggregate scores")
    p_seen.add_argument("--date", help="add: the day it was read, YYYY-MM-DD")
    p_seen.add_argument("--seed-file", dest="seen_seed_file",
                        help="add: the seed file of the kit's set, outside every checkout; "
                        "the kit's reference is written beside it")
    p_seen.add_argument("--number", type=int, help="add: the kit's number in its set")
    p_verify = actions.add_parser("verify", help="decide the properties of a written kit again")
    p_verify.add_argument("folder", help="a kit folder")
    p_verify.add_argument("--no-mutation", action="store_true",
                          help="skip the mutation of P4 (the slow part)")
    p_check = actions.add_parser(
        "check", help="check a study: its files, its probes, and its SDTM with CDISC CORE")
    p_check.add_argument("folder", help="a study folder")
    p_check.add_argument("--no-core", action="store_true", help="skip CDISC CORE")
    p_separate = actions.add_parser(
        "separate", help="P4 by class on a reference study: separated, unseparated (with the "
        "interval of a numeric parameter), inert, separated at dataset level only (ADR-019)")
    p_separate.add_argument("study", choices=("sep01", "cdiscpilot01"),
                            help="the test study of issue #30, or the pilot's SDTM")
    p_separate.add_argument("--vector", default="house", help="cdiscpilot01: the decision "
                            "vector, `house` (the house standard alone for the adverse event "
                            "summary, with its window of 30 days) or `own` (the pilot's own "
                            "vector, every decision, over the kit's pair; std-2d)")
    p_separate.add_argument("--full", action="store_true", help="--vector own: build every "
                            "other value in full, not rebuilt from gold")
    p_separate.add_argument("--write-records", action="store_true", help="--vector own: "
                            "write `separation` and `identifiable` into the pilot's records")
    p_separate.add_argument("--span", type=int, help="how far an integer slot is scanned from "
                            "gold on each side (default 30)")
    p_separate.add_argument("--out", help="the matrix to write; default "
                            "build/separation/<study>[-<vector>].json")
    p_separate.add_argument("--check", help="a matrix written before: hold it against a new "
                            "mutation and print every difference")
    p_natural = actions.add_parser(
        "natural", help="the loop of the natural form: requests, proposals, read-back")
    p_natural.add_argument("step", choices=("requests", "propose", "stand-in",
                                            "readback-requests", "readback", "void",
                                            "status"))
    p_natural.add_argument("file", nargs="?", help="propose, readback: the file a subagent "
                           "wrote")
    p_natural.add_argument("--kits", help="a folder of kits (kit-*) or one kit: the statements "
                           "their natural documents state")
    p_natural.add_argument("--out", help="requests, readback-requests: the request to write")
    p_natural.add_argument("--call", help="propose, readback: the ID of the model call")
    p_natural.add_argument("--request", help="the request the call answered (its hash is "
                           "logged)")
    p_natural.add_argument("--tokens", type=int, help="tokens of the call, as reported")
    p_natural.add_argument("--tool-uses", type=int, help="tool uses of the call, as reported")
    p_natural.add_argument("--seconds", type=int, help="time of the call, as reported")
    p_natural.add_argument("--message", help="propose, readback: the final message of the "
                           "subagent, kept beside its answer")
    p_natural.add_argument("--family", choices=("m1", "m2"), help="requests, propose, void: "
                           "the phrasing family whose rewrites of the catalog's statement "
                           "templates are asked for or stored (ADR-049)")
    p_natural.add_argument("--templates", action="store_true", help="readback-requests, "
                           "readback, status: the rewrites of templates, of every family")
    p_natural.add_argument("--voided-by", help="void: the commit that fixed the defect of "
                           "the call's request")
    p_natural.add_argument("--reason", help="void: why the call counts for nothing")
    p_natural.add_argument("--part", help="requests, readback-requests with templates: part "
                           "I of N (I from 0), so that each subagent gets a share")
    p_natural.add_argument("--filler", action="store_true", help="readback-requests with "
                           "templates: also the accepted filler paragraphs, read again against "
                           "the questions of every entry of the catalog")
    return parser


def _check(root: Path, folder: Path, with_core: bool) -> int:
    from specfirst.gen import gate

    catalog = catalogs.load(catalogs.default_dir(root))
    design = designs.load(folder / "gold" / "design.yaml")
    units = check_units(catalog, design)
    manifest = study.read_manifest(folder)
    problems = gate.hash_differences(manifest["files"], study.file_hashes(folder))
    print(f"{len(manifest['files'])} files against the hashes of study.json: "
          f"{len(problems)} differ")
    log = study.read_probes(folder)
    for which in study.PLACES:
        tables = study.read_tables(folder, which)
        pairs, checked, missing = present.coverage(catalog, design, log, tables, which,
                                                   units=units)
        if which == "visible":  # the visible data carry a sampled part: only what is logged
            missing = [line for line in missing if line.startswith("probe ")]
        parts = sum(1 for record in log
                    if record["data"] == which and "@" in present.part_name(record))
        besides = f" and {parts} parts of a probe for one table" if parts else ""
        print(f"{which}: {checked - parts} probes{besides} logged, {pairs} pairs of "
              f"alternatives, {len(missing)} problems")
        problems += [f"{which}: {line}" for line in missing]
        if with_core:
            report = gate.run_core(root, folder, which)
            _, findings = gate.classify(report, gate.load_explained(), tables, log, which)
            unexplained = gate.report_problems(root, report, tables) + [
                gate.describe(f) for f in findings]
            print(f"{which}: CDISC CORE {report.engine}, {len(report.findings)} findings, "
                  f"{len(unexplained)} unexplained")
            problems += [f"{which}: CORE: {line}" for line in unexplained]
    for problem in problems:
        print(problem)
    print("study: " + ("ok" if not problems else "FAILED"))
    return 0 if not problems else 1


def check_units(catalog: catalogs.Catalog, design: dict) -> tuple[str, ...]:
    """The units whose decisions the probes of a study serve: those of the scope its design
    names (a study of the scope m1, or a kit of it, serves every M1 family; without this
    the check took the units of the slice and passed an m1 study on the slice alone)."""
    from specfirst.gen import scopes

    return scopes.units_of(catalog, designs.scope(design))


def _kits(root: Path, args: argparse.Namespace, seed: str) -> int:
    from specfirst.gen import kits

    out = Path(args.out)
    try:
        if args.action == "kit":
            manifest = kits.generate_checked(root, seed, out, args.split, say=print,
                                             number=args.number, tier=args.documents)
            summary = manifest["properties"]["identifiability"]
            print(f"kit {manifest['id']} ({manifest['split']}): {len(manifest['files'])} files "
                  f"in {out}; P1: two builds have the same bytes; P2 to P4 hold; "
                  f"{len(summary['separated'])} of {summary['decisions']} decisions separated "
                  "on the twin")
        else:
            kits.generate_set(root, seed, args.count, out, first=args.first)
    except kits.KitError as error:
        print(f"cannot write the kit: {error}")
        return 1
    return 0


def main(root: Path, argv: Sequence[str]) -> int:
    args = _parser().parse_args(list(argv))
    if args.action == "check":
        return _check(root, Path(args.folder), not args.no_core)
    if args.action == "natural":
        return _natural(root, args)
    if args.action == "separate":
        return _separate(root, args)
    if args.action == "seen":
        return _seen(root, args)
    if args.action == "verify":
        from specfirst.gen import kits

        problems = kits.check(root, Path(args.folder), print, mutation=not args.no_mutation)
        for problem in problems:
            print(problem)
        print("kit: " + ("ok" if not problems else "FAILED"))
        return 0 if not problems else 1
    try:
        seed = read_seed(root, args.seed, args.seed_file)
    except (SeedError, OSError) as error:
        print(f"cannot read the seed: {error}")
        return 2
    if args.action in ("kit", "kits"):
        return _kits(root, args, seed)
    catalog = catalogs.load(catalogs.default_dir(root))
    if args.action == "design":
        design = ARCHETYPES[args.archetype](seed, study.catalog_label(catalog))
        Path(args.out).write_text(designs.dump(design), encoding="ascii", newline="\n")
        print(f"design of the archetype {args.archetype}: study {designs.study_id(design)}, "
              f"{len(designs.arms(design))} arms, written to {args.out}")
        return 0
    try:
        design = designs.load(Path(args.design))
        domains = tuple(args.domains) if args.domains else sdtm.SLICE_DOMAINS
        unknown = sorted(set(domains) - set(sdtm.DOMAINS))
        if unknown:
            raise study.StudyError(f"unknown domains: {', '.join(unknown)}")
        manifest = study.generate(root, design, seed, Path(args.out), domains)
    except (designs.DesignError, study.StudyError) as error:
        print(f"cannot generate: {error}")
        return 1
    counts = manifest["counts"]
    print(f"study {manifest['study']} for the catalog {study.catalog_label(catalog)}: "
          f"{counts['visible']['subjects']} subjects in the visible data, "
          f"{counts['twin']['subjects']} in the twin, {len(manifest['files'])} files in "
          f"{args.out}")
    return 0


def _separate(root: Path, args: argparse.Namespace) -> int:
    """P4 by class on a reference study (specfirst.gen.separate, ADR-019)."""
    import json

    from specfirst.gen import sep01, separate
    from specfirst.machine import separation
    from specfirst.paths import build_dir
    from specfirst.score.candidate import Machine

    span = separate.SPAN if args.span is None else args.span
    own = args.study == "cdiscpilot01" and args.vector == separate.OWN
    if (args.full or args.write_records) and not own:
        print("--full and --write-records take the pilot's own vector: "
              "cdiscpilot01 --vector own")
        return 1
    try:
        if args.study == "sep01":
            machine = Machine(root)
            records = sep01.records(machine.catalog, machine.house)
            made = separate.Mutation(machine, sep01.data(), sep01.ARMS, records, span).matrix(
                study="sep01")
            name = "sep01"
        elif args.vector == separate.OWN:
            made = separate.own_matrix(root, span, rebuilt=not args.full)
            name = f"cdiscpilot01-{args.vector}"
        else:
            made = separate.pilot_matrix(root, args.vector, span)
            name = f"cdiscpilot01-{args.vector}"
    except separate.SeparationError as error:
        print(f"cannot make the matrix: {error}")
        return 1
    for line in separate.lines(made):
        print(line)
    held = True
    if own:
        if args.write_records and made["problems"]:
            print(f"records not written: the matrix has {len(made['problems'])} problems")
        elif args.write_records:
            for path in separate.write_records(root, made):
                print(f"records written: {path.relative_to(root).as_posix()}")
        found = separate.record_problems(root, made)
        for line in found:
            print(f"  record: {line}")
        print(f"the pilot's records against the matrix: {len(found)} problems")
        held = not found
    if args.check:
        with open(args.check, encoding="ascii") as handle:
            written = json.load(handle)
        found = separation.differences(written, made)
        for line in found:
            print(f"  differs: {line}")
        print(f"the matrix {args.check} against a new mutation: {len(found)} differences")
        return 0 if not found and not made["problems"] and held else 1
    out = Path(args.out) if args.out else build_dir(root) / "separation" / f"{name}.json"
    separate.write(made, out)
    print(f"matrix written to {out}")
    return 0 if not made["problems"] and held else 1


def _kit_folders(folder: Path) -> list[Path]:
    if (folder / "kit.yaml").is_file():
        return [folder]
    return sorted(path for path in folder.glob("kit-*") if (path / "kit.yaml").is_file())


def _natural(root: Path, args: argparse.Namespace) -> int:
    """`specfirst gen natural`: one step of the loop of section 6.6 (ADR-009, decision 6)."""
    import hashlib
    import json

    from specfirst.gen import documents, kits, natural

    catalog = catalogs.load(catalogs.default_dir(root))
    store = natural.Store.load()
    if args.family or args.templates:
        return _families(catalog, store, args)
    wanted: dict[str, dict] = {}
    if args.kits:
        folders = _kit_folders(Path(args.kits))
        if not folders:
            print(f"no kit in {args.kits}")
            return 2
        wanted = natural.statements_of([kits.read_decisions(folder) for folder in folders])
        refused = _secret_kits(root, store.folder, folders)
        if refused and args.step in ("requests", "propose"):
            print(f"the store {store.folder} is inside a checkout, and these kits are not "
                  f"train kits of the gate seed: {', '.join(refused)}. Their statements are "
                  "secret (PLAN.md section 8): set SPECFIRST_REWRITES to a store outside "
                  "every checkout")
            return 2
    if args.step in ("requests", "propose") and not wanted:
        print("give --kits: the statements come from the decisions of kits")
        return 2
    if args.step in ("requests", "readback-requests"):
        if not args.out:
            print("give --out")
            return 2
        request = (natural.rewrite_request(catalog, store, wanted, documents.filler_wanted())
                   if args.step == "requests" else natural.readback_request(catalog, store))
        Path(args.out).write_text(json.dumps(request, indent=1, ensure_ascii=True) + "\n",
                                  encoding="ascii", newline="\n")
        counts = {name: len(request.get(name) or [])
                  for name in ("paragraphs", "items", "filler")}
        print(f"{args.out}: " + ", ".join(f"{count} {name}" for name, count in counts.items()
                                          if count or name == "filler"))
        return 0
    if args.step in ("propose", "readback"):
        if not args.file or not args.call:
            print("give the file the subagent wrote and --call")
            return 2
        if any(item["call"] == args.call for item in store.calls):
            print(f"the call {args.call} is in the store already: nothing is written")
            return 1
        raw = Path(args.file).read_bytes()
        answer = json.loads(raw.decode("ascii"))
        kept = store.folder / "calls"
        kept.mkdir(parents=True, exist_ok=True)
        for name, source in (("request.json", args.request), ("answer.json", args.file),
                             ("message.txt", args.message)):
            if source:
                (kept / f"{args.call}.{name}").write_bytes(Path(source).read_bytes())
        if args.step == "propose":
            lines = natural.propose(catalog, store, wanted, answer, args.call)
            items = len(answer.get("paragraphs") or []) + len(answer.get("filler") or [])
        else:
            lines = natural.readback(catalog, store, answer, args.call)
            items = len(answer.get("items") or []) + len(answer.get("filler") or [])
        store.add_call({
            "call": args.call, "role": "rewrite" if args.step == "propose" else "read-back",
            "model": natural.MODEL, "items": items, "tokens": args.tokens,
            "tool_uses": args.tool_uses, "seconds": args.seconds,
            "request_sha256": hashlib.sha256(Path(args.request).read_bytes()).hexdigest()
            if args.request else None,
            "answer_sha256": hashlib.sha256(raw).hexdigest(),
            "message_sha256": hashlib.sha256(Path(args.message).read_bytes()).hexdigest()
            if args.message else None,
            **({"abstention": natural.NONE} if args.step == "readback" else {})})
        store.save()
        for line in lines:
            print(line)
    records = list(store.paragraphs.values())
    accepted = [r for r in records if r.get("accepted")]
    template = [r for r in accepted if r["attempts"][r["accepted"] - 1]["by"] == "template"]
    open_ = [r for r in records if not r.get("accepted")]
    print(f"store {store.folder}: {len(records)} statements, {len(accepted)} accepted "
          f"({len(template)} by the phrasing template), {len(open_)} open; "
          f"{len(store.accepted_filler())} of {len(store.filler)} filler paragraphs accepted; "
          f"{len(store.calls)} calls, {sum(c.get('tokens') or 0 for c in store.calls)} tokens")
    if wanted:
        missing = sorted(key for key in wanted if store.accepted(wanted[key]["statement"]) is None)
        print(f"the kits state {len(wanted)} statements; without an accepted text: "
              f"{len(missing)}")
    return 0


def _part(text: str | None) -> tuple[int, int] | None:
    if not text:
        return None
    index, _, count = text.partition("/")
    if not (index.isdigit() and count.isdigit() and 0 <= int(index) < int(count)):
        raise ValueError(f"--part is I/N with 0 <= I < N, not '{text}'")
    return int(index), int(count)


def _families(catalog, store, args: argparse.Namespace) -> int:
    """`specfirst gen natural ... --family F | --templates`: one step of the loop on the
    statement templates of the catalog (gen-3b, ADR-049). The store holds no statement of
    any kit, so no kit is named and no seed is secret."""
    import hashlib
    import json
    import statistics

    from specfirst.gen import natural
    from specfirst.gen import natural_families as families

    try:
        part = _part(args.part)
    except ValueError as error:
        print(error)
        return 2
    if args.kits:
        print("--kits does not go with --family or --templates: the templates are the "
              "catalog's")
        return 2
    wanted = families.templates(catalog)
    if args.step in ("requests", "propose") and not args.family:
        print("give --family")
        return 2
    if args.step == "stand-in":
        for line in families.stand_in(catalog, store, wanted):
            print(line)
        store.save()
    if args.step in ("requests", "readback-requests"):
        if not args.out:
            print("give --out")
            return 2
        request = (families.rewrite_request(catalog, store, args.family, wanted, part)
                   if args.step == "requests" else
                   families.readback_request(catalog, store, part, args.filler))
        Path(args.out).write_text(json.dumps(request, indent=1, ensure_ascii=True) + "\n",
                                  encoding="ascii", newline="\n")
        print(f"{args.out}: {len(request['items'])} items"
              + (f", {len(request['filler'])} filler" if args.step == "readback-requests"
                 else ""))
        return 0
    if args.step == "void":
        if not (args.file and args.call and args.request and args.message and args.voided_by
                and args.reason):
            print("give the file the subagent wrote, --call, --request, --message, "
                  "--voided-by and --reason (and --family for a writer's call)")
            return 2
        raw = Path(args.file).read_bytes()
        answer = json.loads(raw.decode("ascii"))
        kept = store.folder / "calls"
        kept.mkdir(parents=True, exist_ok=True)
        writer = args.family is not None
        call = {
            "call": args.call, "role": "rewrite" if writer else "read-back",
            "model": natural.MODEL, "templates": True,
            **({"family": args.family} if writer else {}),
            "items": len(answer.get("items") or []) + (
                0 if writer else len(answer.get("filler") or [])),
            "tokens": args.tokens, "tool_uses": args.tool_uses, "seconds": args.seconds,
            "request_sha256": hashlib.sha256(Path(args.request).read_bytes()).hexdigest(),
            "answer_sha256": hashlib.sha256(raw).hexdigest(),
            "message_sha256": hashlib.sha256(Path(args.message).read_bytes()).hexdigest(),
            **({} if writer else {"abstention": natural.NONE})}
        new = not any(item["call"] == args.call for item in store.calls)
        try:
            line = families.void_call(store, call, {"by": args.voided_by,
                                                    "reason": args.reason})
        except families.FamilyError as error:
            print(error)
            return 1
        # The files of a call in the store already are the bytes it holds: not written again.
        for name, source in (("request.json", args.request), ("answer.json", args.file),
                             ("message.txt", args.message)):
            if new:
                (kept / f"{args.call}.{name}").write_bytes(Path(source).read_bytes())
        store.save()
        print(line)
    if args.step in ("propose", "readback"):
        if not args.file or not args.call:
            print("give the file the subagent wrote and --call")
            return 2
        if any(item["call"] == args.call for item in store.calls):
            print(f"the call {args.call} is in the store already: nothing is written")
            return 1
        raw = Path(args.file).read_bytes()
        answer = json.loads(raw.decode("ascii"))
        kept = store.folder / "calls"
        kept.mkdir(parents=True, exist_ok=True)
        for name, source in (("request.json", args.request), ("answer.json", args.file),
                             ("message.txt", args.message)):
            if source:
                (kept / f"{args.call}.{name}").write_bytes(Path(source).read_bytes())
        calibration = {}
        if args.step == "propose":
            lines = families.propose(catalog, store, args.family, wanted, answer, args.call)
            items = len(answer.get("items") or [])
        else:
            planted, missed = families.check_decoys(catalog, store, answer)
            calibration = {"decoys": {"planted": planted, "missed": len(missed)}}
            lines = families.readback(catalog, store, answer, args.call)
            items = len(answer.get("items") or []) + len(answer.get("filler") or [])
        store.add_call({
            "call": args.call, "role": "rewrite" if args.step == "propose" else "read-back",
            "model": natural.MODEL, "templates": True,
            **({"family": args.family} if args.step == "propose" else {}),
            "items": items, "tokens": args.tokens,
            "tool_uses": args.tool_uses, "seconds": args.seconds,
            "request_sha256": hashlib.sha256(Path(args.request).read_bytes()).hexdigest()
            if args.request else None,
            "answer_sha256": hashlib.sha256(raw).hexdigest(),
            "message_sha256": hashlib.sha256(Path(args.message).read_bytes()).hexdigest()
            if args.message else None, **calibration,
            **({"abstention": natural.NONE} if args.step == "readback" else {})})
        store.save()
        for line in lines:
            print(line)
    voided = sum(1 for call in store.calls if call.get("voided"))
    print(f"store {store.folder}: {len(wanted)} templates of {catalog.label}; "
          f"{len(store.accepted_filler())} of {len(store.filler)} filler paragraphs accepted; "
          f"{len(store.calls)} calls{f' ({voided} voided)' if voided else ''}, "
          f"{sum(c.get('tokens') or 0 for c in store.calls)} tokens")
    for family in families.FAMILIES:
        mine = store.families.get(family, {})
        found = [families.accepted(store, family, template) for template in wanted]
        accepted = [one for one in found if one is not None]
        by_template = [one for one in accepted if one["by"] == "template"]
        waiting = sum(1 for record in mine.values() if not record.get("accepted")
                      and families._waiting(store, record))
        ratios = [one["likeness"] for one in accepted if "likeness" in one]
        median = f"{statistics.median(ratios):.3f}" if ratios else "-"
        given_up = sum(1 for record in mine.values() if not record.get("accepted")
                       and not families._waiting(store, record)
                       and families._written(record) >= families.MAX_ATTEMPTS)
        print(f"  {family}{' (test-only stand-in)' if family in families.TEST_ONLY else ''}: "
              f"{len(accepted)} of {len(wanted)} accepted ({len(by_template)} by a phrasing "
              f"of the catalog), {waiting} waiting for a read-back, {given_up} given up, "
              f"{len(wanted) - len(accepted) - waiting - given_up} to write; median likeness "
              f"to the standard form {median}")
    return 0


def _seen(root: Path, args: argparse.Namespace) -> int:
    from specfirst.gen import splits

    if args.step == "add":
        named = {"--kit": args.kit, "--unit": args.unit, "--by": args.by, "--read": args.read,
                 "--date": args.date, "--seed-file": args.seen_seed_file}
        missing = [flag for flag, value in named.items() if not value]
        if missing:
            print("specfirst gen seen add: give " + ", ".join(missing))
            return 2
        try:
            row = splits.add(root, Path(args.kit), args.unit, args.by, args.read, args.date,
                             Path(args.seen_seed_file), args.number)
        except (splits.SeenError, SeedError, OSError) as error:
            print(f"cannot mark the kit seen: {error}")
            return 1
        print(f"seen: a {row['split']} kit for {row['unit']}, written to {splits.SEEN}; its "
              f"number and ID beside the seed file ({splits.REFS_SUFFIX})")
    said = splits.lines(root)
    print("\n".join(said))
    return 0 if said[-1].endswith("ok") else 1


def _secret_kits(root: Path, store: Path, folders: list[Path]) -> list[str]:
    """The kits whose statements may not go into a store inside a checkout: dev, test and
    sealed kits, but those of the gate seed, whose seed is in the repository (section 8;
    ADR-009, decision 5)."""
    from specfirst.gen import gate2, kits
    from specfirst.gen.rng import seed_sha256

    store = store.resolve()
    inside = any((folder / ".git").exists() for folder in (store, *store.parents))
    if not inside:
        return []
    public = {seed_sha256(kits.kit_seed(gate2.SEED, number))
              for number in range(1, gate2.COUNT + 1)}
    found = []
    for folder in folders:
        manifest = kits.read_manifest(folder)
        if manifest.get("split") != "train" and manifest.get("seed_sha256") not in public:
            found.append(folder.name)
    return found
