"""`specfirst exam`: the seeds of the exam and its job (issue #57; docs/decisions/ADR-041.md;
docs/exam.md).

    specfirst exam check                        kits/seeds/ and every maintained file:
                                                no plaintext seed, no private key
    specfirst exam keygen --out FILE            (the owner) a new key pair: the private
                                                key into FILE, outside every checkout;
                                                the public key printed
    specfirst exam recipient AGE1...            (the owner) the public key into
                                                kits/seeds/seeds.yaml
    specfirst exam encrypt NAME --split dev|test|sealed --kits "N ..." [--freeze TAG]
                           --seed-file FILE     (the owner) a seed file into
                                                kits/seeds/NAME.age, with the kits the
                                                exam runs and a sealed seed's freeze
    specfirst exam kits NAME --round N --out DIR [--freeze TAG]
                                                the job: decrypt (SPECFIRST_SEED_KEY),
                                                refuse, write the seed's kits; counts only
    specfirst exam round N --kits DIR --work DIR --cap USD
                                                the job: the reader through the API
                                                (ANTHROPIC_API_KEY); counts only
    specfirst exam record N --kits DIR --work DIR --out DIR [--freeze TAG]
                                                the job: the round records of #47, after
                                                their content check; counts only
    specfirst exam log FILE [--seed NAME] [--kits DIR]
                                                the content check of the job's log
    specfirst exam workflow                     the rules of .github/workflows/exam.yml
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="specfirst exam", description=__doc__.splitlines()[0])
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("check", help="kits/seeds/ and the maintained files")
    p_keygen = actions.add_parser("keygen", help="a new key pair (the owner's act)")
    p_keygen.add_argument("--out", required=True, help="a new file outside every checkout")
    p_recipient = actions.add_parser("recipient", help="the public key into the index")
    p_recipient.add_argument("recipient", help="age1...")
    p_encrypt = actions.add_parser("encrypt", help="a seed file into kits/seeds/NAME.age")
    p_encrypt.add_argument("name")
    p_encrypt.add_argument("--split", required=True, choices=("dev", "test", "sealed"))
    p_encrypt.add_argument("--kits", required=True,
                           help='the kits of the set the exam runs, at least 5: "5 6 7 15 16"')
    p_encrypt.add_argument("--freeze", help="a sealed seed: the one freeze it serves")
    p_encrypt.add_argument("--seed-file", required=True, help="outside every checkout")
    p_kits = actions.add_parser("kits", help="the exam's kits of a seed (the job)")
    p_kits.add_argument("name")
    p_kits.add_argument("--round", required=True, help="the round number, 1 to 999")
    p_kits.add_argument("--out", required=True, help="an empty folder outside every checkout")
    p_kits.add_argument("--freeze", help="the freeze tag of a sealed exam")
    p_round = actions.add_parser("round", help="the reader on the exam's kits (the job)")
    p_round.add_argument("number", help="the round number, 1 to 999")
    p_round.add_argument("--kits", required=True)
    p_round.add_argument("--work", required=True, help="tasks, runs, cache, the output")
    p_round.add_argument("--cap", required=True, type=float, help="US dollars")
    p_record = actions.add_parser("record", help="the round records of the exam (the job)")
    p_record.add_argument("number", help="the round number, 1 to 999")
    p_record.add_argument("--kits", required=True)
    p_record.add_argument("--work", required=True, help="the folder of `exam round`")
    p_record.add_argument("--out", required=True, help="an empty folder outside every checkout")
    p_record.add_argument("--freeze", help="the freeze tag of a sealed exam")
    p_log = actions.add_parser("log", help="the content check of a log of the job")
    p_log.add_argument("file")
    p_log.add_argument("--seed", help="the seed the job opened (key in SPECFIRST_SEED_KEY)")
    p_log.add_argument("--kits", help="the folder of the kits the job wrote")
    actions.add_parser("workflow", help="the rules of .github/workflows/exam.yml")
    return parser


def main(root: Path, argv: Sequence[str]) -> int:
    from specfirst.exam import job, seeds, workflow
    from specfirst.gen.command import SeedError

    args = _parser().parse_args(list(argv))
    if args.action == "check":
        found = seeds.lines(root)
        print("\n".join(found))
        return 0 if found[-1].endswith("ok") else 1
    if args.action == "workflow":
        found = workflow.check(root)
        print("\n".join(found) if found else
              f"{workflow.PATH}: the key of the exam only in the step of the environment "
              f"{workflow.ENVIRONMENT}, every action pinned, counts only")
        return 1 if found else 0
    if args.action == "kits":
        return job.write_kits(root, args.name, Path(args.out), args.freeze, print,
                              round_text=args.round)
    if args.action == "round":
        return job.run_round(root, args.number, Path(args.kits), Path(args.work), args.cap,
                             print)
    if args.action == "record":
        return job.record_round(root, args.number, Path(args.kits), Path(args.work),
                                Path(args.out), args.freeze, print)
    if args.action == "log":
        kits = Path(args.kits) if args.kits else None
        try:
            secrets = job.secrets_of(root, args.seed, kits)
            content = job.content_of(root, job.kit_folders(kits))
        except seeds.SealError:
            print("exam: FAILED (SealError)")
            return 1
        found = job.log_lines(Path(args.file).read_text(encoding="utf-8", errors="replace"),
                              secrets, content)
        print("\n".join(found))
        return 0 if found[-1] == "exam: ok" else 1
    try:
        if args.action == "keygen":
            recipient = seeds.keygen(Path(args.out))
            print(f"the private key is in {args.out} (mode 600): keep it, never commit it")
            print(f"the public key: {recipient}")
            print(f"next: specfirst exam recipient {recipient}")
        elif args.action == "recipient":
            print(f"written: {seeds.set_recipient(root, args.recipient)}")
        elif args.action == "encrypt":
            made = seeds.encrypt(root, args.name, args.split, args.seed_file,
                                 seeds.parse_kits(args.kits), args.freeze)
            print(f"written: {seeds.FOLDER}/{made['name']}{seeds.SUFFIX} ({made['split']}, "
                  f"{len(made['kits'])} kits"
                  + (f", the freeze {made['freeze']}" if made["freeze"] else "")
                  + f"), plaintext SHA-256 {made['sha256']}")
    except (seeds.SealError, SeedError, OSError) as error:
        print(f"refused: {error}")
        return 1
    return 0
