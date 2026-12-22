"""The exam's job: kits from a sealed seed, the reader on them, counts only (issue #57;
docs/decisions/ADR-041.md; .github/workflows/exam.yml; docs/exam.md).

    kits    decrypt the seed NAME (key in SPECFIRST_SEED_KEY), refuse, write the kits
            that kits/seeds/seeds.yaml names for it
    round   the reader through the API on those kits (ADR-037), its output in a file
    record  the round records of #47 of those runs, into a folder of their own: the
            job's one artifact
    log     the content check of the job's log

Before the owner's steps are done (docs/exam.md), the job is reported, not failed:
while kits/seeds/seeds.yaml names no recipient or no seed, or the secret
SPECFIRST_SEED_KEY is not set, `kits` says which (a line of the log and, under Actions,
a notice) and writes no kit; `round` and `record` find no kit and say they did not run.

Refused before any kit is written:

- a round number that docs/rounds/ holds already for any unit: a record is written once
  (ADR-039), and every unit of an exam is recorded under the same number;
- a kit of a dev or test seed whose number gives another split (a train kit: the
  units train on train kits; a round record never names a kit, ADR-039, so the
  split of its number is what the job can hold a kit to);
- a kit on the seen list of #37 for any unit (one run reads every unit of a kit);
- a sealed seed without a freeze tag, with a tag other than the one freeze the index
  names for it, or with a tag for which a sealed round record exists in docs/rounds/
  (`conditions.split` sealed, `conditions.freeze` the tag): a sealed exam runs once
  per freeze, and a sealed seed's kits once;
- a sealed seed whose code is not that of its freeze (review N9; ADR-041, the
  amendment of 2026-12-11, which lifted the wait of sealed exams): a freeze tag the
  repository does not hold; a held path of the checkout (fail closed: every path but
  docs/, kits/, tests/, scripts/, the rest of .github/ and the texts of the top folder;
  `freeze.held`) whose content is not that of the tag's commit; or,
  as a second guard, a unit of the catalog the kits are written with, the core reader
  or the machine whose hash (ADR-031) is not the tag's (`specfirst.exam.freeze`);
- a seed of the index that is also the seed of another name, when one of them is
  sealed (a kit's seed does not depend on the split);
- a sealed seed while its kits would be written in a test-only phrasing family (until
  gen-3c every sealed seed: the held-out family is the stand-in h0-test; ADR-041, the
  amendment of 2026-12-13), unless the keyword `allow_test_only`, which only the gate
  exam-2 passes: its driver as a constant, its check "refusals" in its own process
  (`workflow.test_only_problems` holds the package to that).

Refused once a kit is written, the kits written removed: a kit of any split whose
manifest names a test-only family (`documents.test_only`; the same amendment). `record`
makes no sealed round of such a kit either (`rounds.make`; ADR-041, amendment of read-3d).

`record` writes no record, and the job uploads none, for a sealed round whose record
of a unit scores no line, or whose checkout's code or record's hashes are not its
freeze's (review N9), or for
a round whose line holds some of the seed's kits and not all (review N5 of read-1e:
two rounds' kit sets are equal or share none).

The kits are those the index names for the seed, written once with it: every round of
one seed has the same kits (review N5 of read-1e; `specfirst.exam.seeds`). They are
held to the rules above again, in case the index was written by hand.

What the job prints is held to `LINE_FORMS`: fixed words, integers, amounts in US
dollars and the labels of closed lists (a seed's name of kits/seeds/seeds.yaml, a
split, a freeze tag, a unit). Each line is also put to #47's content check
(`specfirst.score.roundcheck.why`), the line and each label in it, against what the
kits of the run hold: kit IDs, the SHA-256 of each kit.yaml, the seeds, decision IDs,
the strings of gold values, the canaries, and anything of the form of a kit ID or a
SHA-256. A block list adds each line of the seed and each kit's seed. `log_problems`
holds the whole log to the same rules; no line it refuses is repeated. The mask
commands (`::add-mask::`, one per line of the seed, which the runner takes and never
shows) go to their own descriptor (`exam kits --mask-fd 3`), past the log file the
steps write: a mask command in that file holds a line of the seed, and is refused.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import re
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path

from specfirst.exam import freeze as freezes
from specfirst.exam import seeds, workflow

Out = Callable[[str], None]
TAG = seeds.TAG
ROUNDS = "docs/rounds"
MAX_KITS = seeds.MAX_KITS
MAX_ROUND = 999
MIN_KITS = seeds.MIN_KITS
WITHHELD = "exam: a line withheld by the content check"
KIT_FOLDER = re.compile(r"^kit-([0-9]{3})$")
MASK = "::add-mask::"
NOTICE = "::notice title=exam::"
NOT_RUN_SEEDS = ("exam: not run: kits/seeds/seeds.yaml names no recipient or no seed yet "
                 "(docs/exam.md, steps 4 and 5)")
NOT_RUN_KEY = ("exam: not run: the secret SPECFIRST_SEED_KEY of the environment exam is not "
               "set (docs/exam.md, steps 1 to 3)")
# What #47's content check says a string is (specfirst.score.roundcheck.why), without the
# source of a canary; and the two kinds of the block list.
KINDS = ("a kit ID", "the SHA-256 of a kit.yaml", "a seed", "a decision ID",
         "a string of a gold decision value", "a string of a run's canary list",
         "a string of the form of a kit ID", "a SHA-256 that is no hash of this checkout",
         "a line of the seed", "a kit's seed")

NO_LINE = "exam: refused: a sealed round whose record of a unit scores no line is not kept"
_TOKENS = {"<LABEL>": r"[a-z][a-z0-9-]{0,39}", "<TAG>": seeds.TAG.pattern[1:-1],
           "<N>": r"[0-9]{1,6}", "<USD>": r"[0-9]{1,6}\.[0-9]{2}"}
_STRINGS = ("<LABEL>", "<TAG>")  # the groups that #47's content check reads


def _form(text: str) -> re.Pattern[str]:
    """A line form: a regular expression whose tokens become named groups, `s<i>` for a
    label or a tag, `n<i>` for a number."""
    pattern = ""
    for index, piece in enumerate(re.split(r"(<LABEL>|<TAG>|<N>|<USD>)", text)):
        if piece in _TOKENS:
            pattern += f"(?P<{'s' if piece in _STRINGS else 'n'}{index}>{_TOKENS[piece]})"
        else:
            pattern += piece
    return re.compile(f"^{pattern}$")


LINE_FORMS = tuple(_form(form) for form in (
    r"exam: seed <LABEL> \((dev|test|sealed)\), <N> kits, round <N>",
    r"exam: sealed for the freeze <TAG>",
    r"exam: refused: kit <N> of the set is a (train|dev|test) kit, not a (dev|test) kit",
    r"exam: refused: kit <N> of the set is on the seen list",
    r"exam: refused: the sealed kits would be written in the test-only family <LABEL>",
    r"exam: refused: kit <N> of the set is of the test-only family <LABEL>",
    r"exam: refused: a sealed round of the freeze <TAG> exists \(<N> records?\)",
    r"exam: refused: a sealed seed needs a freeze tag",
    r"exam: refused: a freeze tag is for a sealed seed only",
    r"exam: refused: the seed <LABEL> serves another freeze",
    r"exam: refused: the seed <LABEL> is also the seed <LABEL> of the index",
    r"exam: refused: the freeze <TAG> is no tag of the repository",
    "exam: refused: (" + "|".join(re.escape(part) for part in (*freezes.NAMED, freezes.OTHER))
    + ") differs from the freeze <TAG>",
    r"exam: refused: the unit <LABEL> differs from the freeze <TAG>",
    r"exam: refused: the (core reader|machine) differs from the freeze <TAG>",
    r"exam: the code is that of the freeze <TAG>",
    re.escape(NO_LINE),
    rf"exam: refused: the kits are 1 to {MAX_KITS}, each once",
    rf"exam: refused: an exam takes at least {MIN_KITS} kits",
    rf"exam: refused: a round is a number from 1 to {MAX_ROUND}",
    r"exam: refused: round <N> is recorded already \(<N> units?\)",
    r"exam: refused: the folder of the (kits|records) lies outside every checkout and is "
    r"empty",
    r"exam: <N> kits written \((dev|test|sealed)\)",
    r"exam: round: <N> runs, <N> scored, <N> failed, <N> not started; USD <USD> of a cap "
    r"of USD <USD>",
    r"exam: round: no kits, not run",
    r"exam: record: no kits, not run",
    r"exam: record: <LABEL>, round <N>: <N> kits, <N> lines, <N> runs left out; the "
    r"content check passed",
    r"exam: the seed <LABEL> is not in kits/seeds/seeds\.yaml",
    re.escape(NOT_RUN_SEEDS),
    re.escape(NOT_RUN_KEY),
    re.escape(NOTICE + NOT_RUN_SEEDS[len("exam: "):]),
    re.escape(NOTICE + NOT_RUN_KEY[len("exam: "):]),
    r"exam: the key does not open the seed <LABEL>, or the seed is not the one of its index",
    r"exam: FAILED \([A-Za-z]{1,40}\)",
    r"exam: log: <N> lines, <N> problems",
    r"exam: log: line <N> is not a line of the exam's own",
    r"exam: log: line <N> holds (" + "|".join(re.escape(kind) for kind in KINDS) + ")",
    # The step before the kits: `exam check --history` and `exam workflow`.
    r"seeds: <N> encrypted \(dev <N>, test <N>, sealed <N>\); (a recipient|no recipient yet)",
    r"seeds: the history: <N> blobs read",
    r"seeds: (ok|FAILED)",
    re.escape(workflow.OK),
    re.escape(WITHHELD),
    r"exam: ok",
    r"exam: FAILED",
))


class Refused(RuntimeError):
    """The job may not go on: the line says why, in a form of LINE_FORMS."""


def form_of(line: str) -> re.Match[str] | None:
    for form in LINE_FORMS:
        found = form.match(line)
        if found:
            return found
    return None


def allowed(line: str) -> bool:
    return form_of(line) is not None


def content_kind(line: str, content) -> str | None:
    """What #47's content check finds in a line of a form of LINE_FORMS: the kind of the
    first string it refuses (the line, then each label in it), or None."""
    from specfirst.score import roundcheck

    found = form_of(line)
    if found is None or content is None:
        return None
    strings = [line] + [value for name, value in found.groupdict().items()
                        if name.startswith("s") and value]
    for text in strings:
        kind = roundcheck.why(text, content)
        if kind != roundcheck.OUTSIDE:
            return kind.split(" (from ", 1)[0]
    return None


def say_checked(out: Out, secrets: Callable[[], Iterable[str]],
                content: Callable[[], object] = lambda: None) -> Callable[[str], bool]:
    """A printer that prints a line only when it has a form of LINE_FORMS, holds no secret
    of the block list and passes #47's content check; it prints WITHHELD instead and
    answers False."""
    def say(line: str) -> bool:
        if (allowed(line) and not any(secret and secret in line for secret in secrets())
                and content_kind(line, content()) is None):
            out(line)
            return True
        out(WITHHELD)
        return False
    return say


def sealed_records(root: Path, freeze: str) -> list[Path]:
    """The round records of docs/rounds/ of a sealed round of the freeze `freeze`."""
    found = []
    for path in sorted((root / ROUNDS).glob("*/round-*.json")):
        try:
            conditions = json.loads(path.read_text(encoding="ascii")).get("conditions") or {}
        except (OSError, ValueError, AttributeError):
            continue
        if conditions.get("split") == "sealed" and conditions.get("freeze") == freeze:
            found.append(path)
    return found


def recorded(root: Path, number: int) -> list[Path]:
    """The records of docs/rounds/ of the round `number`, for any unit."""
    return sorted((root / ROUNDS).glob(f"*/round-{number:03d}.json"))


def parse_round(text: str) -> int:
    if not re.fullmatch(r"[0-9]{1,3}", str(text).strip()) or not (
            1 <= int(text) <= MAX_ROUND):
        raise Refused(f"exam: refused: a round is a number from 1 to {MAX_ROUND}")
    return int(text)


def round_name(number: int) -> str:
    """The name of the exam's round in the harness's folders (specfirst.harness.ledger)."""
    return f"exam-{number:03d}"


def parse_numbers(kits: object) -> list[int]:
    """The kits the index names for a seed, held to their form again."""
    numbers = kits if isinstance(kits, list) else []
    if not numbers or not all(type(n) is int for n in numbers) or len(set(numbers)) != len(
            numbers) or not all(1 <= n <= MAX_KITS for n in numbers):
        raise Refused(f"exam: refused: the kits are 1 to {MAX_KITS}, each once")
    if len(numbers) < MIN_KITS:
        raise Refused(f"exam: refused: an exam takes at least {MIN_KITS} kits")
    return numbers


def kit_split(seed_split: str, number: int) -> str:
    from specfirst.gen import kits as genkits

    return "sealed" if seed_split == "sealed" else genkits.split_of(number)


def test_only_family(split: str) -> str | None:
    """The test-only phrasing family the kits of a seed of `split` would be written in, or
    None (ADR-049, decision 4: a sealed kit draws every paragraph from the held-out family,
    any other kit never; until gen-3c the held-out family is the stand-in h0-test)."""
    from specfirst.gen import decisions
    from specfirst.gen import natural_families as families

    family = decisions.HELD_OUT["phrasing"]
    return family if split == "sealed" and family in families.TEST_ONLY else None


def refusals(root: Path, name: str, split: str, seed: str, numbers: list[int],
             freeze: str | None, serves: str | None = None, *,
             allow_test_only: bool = False) -> list[str]:
    """Every refusal of a set of exam kits, in a form of LINE_FORMS. `serves` is the
    freeze the index names for a sealed seed. A seed whose kits would be written in a
    test-only family is refused unless `allow_test_only`, which only the gate exam-2
    passes, for its throwaway seed (ADR-041, the amendment of 2026-12-13)."""
    from specfirst.gen import kits as genkits
    from specfirst.gen import splits

    found = []
    family = None if allow_test_only else test_only_family(split)
    if family:
        found.append(f"exam: refused: the sealed kits would be written in the test-only "
                     f"family {family}")
    sha = seeds.digest(seed)
    for other, entry in sorted((seeds.load(root).get("seeds") or {}).items()):
        if other != name and isinstance(entry, dict) and entry.get("sha256") == sha and (
                "sealed" in (split, entry.get("split"))):
            found.append(f"exam: refused: the seed {name} is also the seed {other} of the "
                         "index")
    if split == "sealed":
        if not freeze:
            return found + ["exam: refused: a sealed seed needs a freeze tag"]
        if freeze != serves:
            found.append(f"exam: refused: the seed {name} serves another freeze")
        records = sealed_records(root, freeze)
        if records:
            found.append(f"exam: refused: a sealed round of the freeze {freeze} exists "
                         f"({len(records)} record{'' if len(records) == 1 else 's'})")
    elif freeze:
        return found + ["exam: refused: a freeze tag is for a sealed seed only"]
    else:
        for number in numbers:
            if genkits.split_of(number) != split:
                found.append(f"exam: refused: kit {number} of the set is a "
                             f"{genkits.split_of(number)} kit, not a {split} kit")
    seen = {str(row.get("kit")) for row in splits.load(root)}
    for number in numbers:
        if seeds.digest(genkits.kit_seed(seed, number)) in seen:
            found.append(f"exam: refused: kit {number} of the set is on the seen list")
    return found


def not_run(root: Path, environ: Mapping[str, str]) -> list[str]:
    """The owner's steps not done yet, as the lines that say so (empty: all done)."""
    index = seeds.load(root)
    missing = []
    if index.get("recipient") is None or not index.get("seeds"):
        missing.append(NOT_RUN_SEEDS)
    if not environ.get(seeds.KEY_VARIABLE, "").strip():
        missing.append(NOT_RUN_KEY)
    return missing


def _empty_outside(root: Path, out: Path, what: str) -> Path:
    from specfirst.gen.command import SeedError, outside_checkouts

    out = Path(out).expanduser().resolve()
    line = f"exam: refused: the folder of the {what} lies outside every checkout and is empty"
    try:
        outside_checkouts(out, root)
    except SeedError as error:
        raise Refused(line) from error
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise Refused(line)
    return out


def test_only_marks(folder: Path) -> list:
    """The test-only families the manifest of the kit in `folder` names
    (`rounds.test_only_marks`)."""
    from specfirst.gen import kits as genkits
    from specfirst.score import rounds

    return rounds.test_only_marks(genkits.read_manifest(folder))


def _remove_kits(out: Path, given: bool) -> None:
    """The kits written into `out`, removed; `out` too when the job made it. A removal
    that fails raises, and the job fails as "exam: FAILED (<the OSError's class>)"."""
    import shutil

    if not given:
        shutil.rmtree(out)
        return
    for path in out.iterdir():
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        else:
            path.unlink()


def write_kits(root: Path, name: str, out: Path, freeze: str | None, say: Out,
               environ: Mapping[str, str] | None = None, round_text: str = "1",
               state: Path | None = None, mask: Out | None = None,
               repo: Path | None = None, *, allow_test_only: bool = False) -> int:
    """`exam kits`: decrypt, refuse, write the seed's kits into `out`. Returns an exit code.
    `state` holds kits/seeds/, kits/seen.yaml and docs/rounds/ (default: the checkout,
    whose standard writes the kits; the gate gives a scratch folder), and `repo` the
    repository that holds the tag of a sealed seed's freeze (default: the checkout;
    review P12-N4). Under Actions the mask commands
    of the seed's lines go to `mask` (in the workflow a descriptor past the log file), or
    else to `say`, where the log check refuses them. `allow_test_only` (keyword only)
    lets kits of a test-only family be written: the gate exam-2's throwaway seed only;
    the command line has no option for it (ADR-041, the amendment of 2026-12-13)."""
    import os

    from specfirst.gen import kits as genkits

    environ = os.environ if environ is None else environ
    state = root if state is None else state
    secrets: list[str] = []
    printer = say_checked(say, lambda: secrets)
    try:
        if freeze is not None and not TAG.match(freeze):
            raise Refused("exam: FAILED (FreezeTag)")
        number = parse_round(round_text)
        out = _empty_outside(root, out, "kits")
        missing = not_run(state, environ)
        if missing:
            for line in missing:
                if environ.get("GITHUB_ACTIONS") == "true":
                    say(NOTICE + line[len("exam: "):])
                printer(line)
            return 0
        try:
            entry = seeds.entry_of(state, name)
        except seeds.SealError as error:
            raise Refused(f"exam: the seed {name} is not in kits/seeds/seeds.yaml"
                          if seeds.NAME.match(name) else "exam: FAILED (SeedName)") from error
        try:
            seed = seeds.open_seed(state, name, environ)
        except seeds.SealError as error:
            raise Refused(f"exam: the key does not open the seed {name}, or the seed is not "
                          "the one of its index") from error
        secrets += [line.strip() for line in seed.splitlines() if line.strip()]
        for line in seeds.mask_lines(seed, environ):
            (mask or say)(line)
        numbers = parse_numbers(entry.get("kits"))
        printer(f"exam: seed {name} ({entry['split']}), {len(numbers)} kits, round {number}")
        if freeze:
            printer(f"exam: sealed for the freeze {freeze}")
        done = recorded(state, number)
        refused = ([f"exam: refused: round {number} is recorded already ({len(done)} unit"
                    f"{'' if len(done) == 1 else 's'})"] if done else [])
        refused += refusals(state, name, entry["split"], seed, numbers, freeze,
                            entry.get("freeze"), allow_test_only=allow_test_only)
        frozen = entry["split"] == "sealed" and bool(freeze)
        if frozen:
            refused += freezes.kits_problems(root, root if repo is None else repo, freeze)
        if refused:
            for line in refused:
                printer(line)
            raise Refused("exam: FAILED")
        if frozen:
            printer(f"exam: the code is that of the freeze {freeze}")
        given = out.exists()
        for kit_number in numbers:
            kit_seed = genkits.kit_seed(seed, kit_number)
            secrets.append(kit_seed)
            folder = out / f"kit-{kit_number:03d}"
            manifest = genkits.generate(root, kit_seed, folder,
                                        kit_split(entry["split"], kit_number), with_r=False,
                                        number=kit_number)
            secrets += [manifest["id"], manifest["study"]["id"], manifest["seed_sha256"],
                        hashlib.sha256((folder / genkits.MANIFEST).read_bytes()).hexdigest()]
            # A kit of any split written in a test-only family: no exam counts it, and no
            # round reads the kits written (ADR-041, the amendment of 2026-12-13).
            marked = test_only_marks(folder)
            if marked and not allow_test_only:
                _remove_kits(out, given)
                raise Refused(f"exam: refused: kit {kit_number} of the set is of the "
                              f"test-only family {marked[0]}")
        printer(f"exam: {len(numbers)} kits written ({entry['split']})")
    except Refused as stop:
        printer(str(stop))
        if str(stop) != "exam: FAILED":
            printer("exam: FAILED")
        return 1
    except Exception as error:  # noqa: BLE001 - a message may name a kit: the class only
        printer(f"exam: FAILED ({type(error).__name__})")
        return 1
    return 0 if printer("exam: ok") else 1


def kit_folders(kits_dir: Path | None) -> list[Path]:
    """The kit folders of the job's folder of kits (none when it does not exist)."""
    from specfirst.gen import kits as genkits

    if kits_dir is None or not Path(kits_dir).is_dir():
        return []
    return sorted(path for path in Path(kits_dir).iterdir()
                  if (path / genkits.MANIFEST).is_file())


def content_of(root: Path, folders: list[Path]):
    """What #47's content check holds a line against: the secrets of these kits."""
    from specfirst.score import roundcheck

    return roundcheck.secrets_of(root, folders)


def run_round(root: Path, round_text: str, kits_dir: Path, work: Path, cap_usd: float,
              say: Out, mode: str = "live", transport=None) -> int:
    """`exam round`: the reader through the API on every kit of `kits_dir`; what the
    harness prints goes to `work`/round.out, never to the log; the log gets counts."""
    from specfirst.harness import api, ledger

    held_back: dict = {"secrets": [], "content": None}
    printer = say_checked(say, lambda: held_back["secrets"], lambda: held_back["content"])
    try:
        folders = kit_folders(kits_dir)
        held_back["secrets"] = _kit_secrets(folders)
        held_back["content"] = content_of(root, folders)
        number = parse_round(round_text)
    except Refused as stop:
        printer(str(stop))
        printer("exam: FAILED")
        return 1
    except Exception as error:  # noqa: BLE001 - a message may name a kit: the class only
        printer(f"exam: FAILED ({type(error).__name__})")
        return 1
    if not folders:
        return 0 if printer("exam: round: no kits, not run") else 1
    work.mkdir(parents=True, exist_ok=True)
    cache = api.Cache(work / "cache")
    held = io.StringIO()
    try:
        with contextlib.redirect_stdout(held), contextlib.redirect_stderr(held):
            book, _made = ledger.run_round(root, folders, work / "tasks", work / "runs",
                                           cache, round_name(number), mode, cap_usd,
                                           api.Policy(), transport=transport)
    except Exception as error:  # noqa: BLE001 - a message may name a kit: the class only
        (work / "round.out").write_text(held.getvalue(), encoding="utf-8")
        printer(f"exam: FAILED ({type(error).__name__})")
        return 1
    (work / "round.out").write_text(held.getvalue(), encoding="utf-8")
    printer(f"exam: round: {len(folders)} runs, {book['scored']} scored, {book['failed']} "
            f"failed, {len(book['not_started'])} not started; USD {book['usd']:.2f} of a cap "
            f"of USD {cap_usd:.2f}")
    good = not book["failed"] and not book["not_started"]
    return 0 if printer("exam: ok" if good else "exam: FAILED") and good else 1


def left_out(record: dict) -> int:
    """The runs a record leaves out, in all: by kind, and failed by kind."""
    kinds = record.get("left_out") or {}
    return sum(int(value or 0) for key, value in kinds.items()
               if key not in ("failed", "kits_without_run")) + sum(
        int(value) for value in (kinds.get("failed") or {}).values())


def record_round(root: Path, round_text: str, kits_dir: Path, work: Path, out: Path,
                 freeze: str | None, say: Out, repo: Path | None = None, *,
                 allow_test_only: bool = False) -> int:
    """`exam record`: the round record of #47 of each unit the runs read, written into
    `out` (an empty folder outside every checkout) after its content check, and held
    again to the check of a committed record (`rounds.content_problems`). What scoring
    prints goes to `work`/record.out; the log gets counts. No record is kept of a sealed
    round whose record of a unit scores no line (NO_LINE) or names a hash that is not
    that of the commit of its freeze tag in `repo` (default: the checkout; review N9),
    or of a round with a line that holds some of the kits and not all (`PartialLine`).
    `allow_test_only`, which only the gate exam-2 passes, is handed on to `rounds.make`."""
    import shutil

    from specfirst.score import rounds

    held_back: dict = {"secrets": [], "content": None}
    printer = say_checked(say, lambda: held_back["secrets"], lambda: held_back["content"])
    held = io.StringIO()
    written: list[Path] = []
    try:
        folders = kit_folders(kits_dir)
        held_back["secrets"] = _kit_secrets(folders)
        held_back["content"] = content_of(root, folders)
        if freeze is not None and not TAG.match(freeze):
            raise Refused("exam: FAILED (FreezeTag)")
        number = parse_round(round_text)
        if not folders:
            return 0 if printer("exam: record: no kits, not run") else 1
        out = _empty_outside(root, out, "records")
        runs = Path(work) / "runs" / round_name(number)
        with contextlib.redirect_stdout(held), contextlib.redirect_stderr(held):
            units = sorted({str(unit) for run in rounds.find_runs([runs])
                            for unit in ((run.record.get("task") or {}).get("units") or [])})
            made = [rounds.make(root, unit, number, [runs], Path(kits_dir), freeze or None,
                                kit_sets="seeds", allow_test_only=allow_test_only)
                    for unit in units]
            for item in made:
                written.append(rounds.write(root, item, out))
        if not made:
            raise Refused("exam: FAILED (NoUnit)")
        for item in made:
            if rounds.content_problems(item.record):
                raise Refused("exam: FAILED (ContentCheck)")
        if any(line.get("kits") != len(folders) for item in made
               for line in item.record.get("lines") or []):
            raise Refused("exam: FAILED (PartialLine)")
        if freeze and any(not item.record.get("lines") for item in made):
            raise Refused(NO_LINE)
        if freeze:
            frozen = freezes.record_problems(root, [item.record for item in made],
                                             root if repo is None else repo, freeze)
            for line in frozen:
                printer(line)
            if frozen:
                raise Refused("exam: FAILED")
        for item in made:
            record = item.record
            printer(f"exam: record: {record['unit']}, round {number}: "
                    f"{record['kits']['count']} kits, {len(record['lines'])} lines, "
                    f"{left_out(record)} runs left out; the content check passed")
    except Refused as stop:
        _remove(written, shutil)
        if str(stop).startswith("exam: refused"):
            printer(str(stop))
            printer("exam: FAILED")
        else:
            printer(str(stop))
        return 1
    except Exception as error:  # noqa: BLE001 - a message may name a kit: the class only
        _remove(written, shutil)
        printer(f"exam: FAILED ({type(error).__name__})")
        return 1
    finally:
        Path(work).mkdir(parents=True, exist_ok=True)
        (Path(work) / "record.out").write_text(held.getvalue(), encoding="utf-8")
    return 0 if printer("exam: ok") else 1


def _remove(paths: list[Path], shutil) -> None:
    """A record that is not to leave the runner is removed with its unit's folder."""
    for path in paths:
        shutil.rmtree(path.parent, ignore_errors=True)


def _kit_secrets(kit_dirs: Iterable[Path]) -> list[str]:
    from specfirst.gen import kits as genkits

    found = []
    for kit_dir in kit_dirs:
        manifest = genkits.read_manifest(kit_dir)
        found += [str(manifest.get("id")), str((manifest.get("study") or {}).get("id")),
                  str(manifest.get("seed_sha256")),
                  hashlib.sha256((kit_dir / genkits.MANIFEST).read_bytes()).hexdigest()]
    return [item for item in found if item and item != "None"]


def secrets_of(root: Path, name: str | None, kits_dir: Path | None,
               environ: Mapping[str, str] | None = None,
               state: Path | None = None) -> dict[str, list[str]]:
    """The block list of a run: the seed's lines, each kit's seed, ID and hashes. The
    kits' seeds need the key; without it the kits' own files still give the rest. A run
    that wrote no kit (the owner's steps not done) opened no seed: then a seed that
    cannot be opened is no error."""
    from specfirst.gen import kits as genkits

    found: dict[str, list[str]] = {"a line of the seed": [], "a kit's seed": [],
                                   "a kit ID": [], "the SHA-256 of a kit.yaml": []}
    folders = kit_folders(kits_dir)
    seed = None
    if name:
        try:
            seed = seeds.open_seed(root if state is None else state, name, environ)
        except seeds.SealError:
            if folders:
                raise
    if seed:
        found["a line of the seed"] = [line.strip() for line in seed.splitlines()
                                       if line.strip()]
    for kit_dir in folders:
        manifest = genkits.read_manifest(kit_dir)
        found["a kit ID"] += [str(manifest["id"]), str(manifest["study"]["id"])]
        found["the SHA-256 of a kit.yaml"] += [str(manifest["seed_sha256"]), hashlib.sha256(
            (kit_dir / genkits.MANIFEST).read_bytes()).hexdigest()]
        number = KIT_FOLDER.match(kit_dir.name)
        if seed and number:
            found["a kit's seed"].append(genkits.kit_seed(seed, int(number.group(1))))
    return found


ACTIONS_PREFIX = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z ")


def log_problems(text: str, secrets: Mapping[str, Iterable[str]], content=None) -> list[str]:
    """The content check of a log of the exam's steps: every line is a line of the
    exam's own (LINE_FORMS), holds nothing of the block list and passes #47's content
    check (`content`, specfirst.score.roundcheck.Secrets of the run's kits). A mask
    command has no place in it: the job writes them past the log file."""
    found = []
    kinds = {kind: [item for item in items if item] for kind, items in secrets.items()}
    for number, raw in enumerate(text.splitlines(), start=1):
        line = ACTIONS_PREFIX.sub("", raw).rstrip()
        if not line:
            continue
        hits = [kind for kind, items in kinds.items() if any(item in raw for item in items)]
        if hits:
            found.append(f"exam: log: line {number} holds {hits[0]}")
        elif not allowed(line):
            found.append(f"exam: log: line {number} is not a line of the exam's own")
        else:
            kind = content_kind(line, content)
            if kind:
                found.append(f"exam: log: line {number} holds {kind}")
    return found


def log_lines(text: str, secrets: Mapping[str, Iterable[str]], content=None) -> list[str]:
    found = log_problems(text, secrets, content)
    count = sum(1 for line in text.splitlines() if line.strip())
    return [f"exam: log: {count} lines, {len(found)} problems", *found,
            "exam: ok" if not found else "exam: FAILED"]
