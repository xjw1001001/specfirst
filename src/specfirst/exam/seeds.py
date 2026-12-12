"""Seed files encrypted to the key of the exam (issue #57; docs/decisions/ADR-041.md).

The seed of a dev, test or sealed kit is a secret: gold can be rebuilt from it
(PLAN.md section 6.7). Encrypted in the age format to a key whose private half
lives only in an Actions secret of the protected environment `exam` (never on
the machine the agents use: docs/exam.md, step 2), it can be committed: a
contributor or an agent sees scores only.

    kits/seeds/README.md     what the folder is (no secret)
    kits/seeds/seeds.yaml    format 1; recipient: the public key (age1...), or null
                             before the owner made the key pair; seeds: per name its
                             split (dev, test or sealed), the SHA-256 of the
                             plaintext seed file, the kits of its set that the exam
                             runs (`kits`) and, for a sealed seed, the one freeze it
                             serves (`freeze`; null for dev and test)
    kits/seeds/<name>.age    the seed file, encrypted to the recipient, ASCII armored

The private key reaches a process only through the environment variable
SPECFIRST_SEED_KEY. A seed is decrypted in memory and never written by the job
(its mask commands go past the job's log file, `specfirst.exam.job`); its
SHA-256 must be the one of the index. `encrypt --new` makes a seed in memory
(64 hexadecimal digits from `secrets`), so that no plaintext seed file exists at
all. `problems` holds the folder to that shape and every maintained file of the
checkout to one more rule: none holds a plaintext seed of the index or of a seen
kit, or a private key. A seed is found as the whole file, as a line, as a run of
32 or more of the characters A-Z a-z 0-9 _ - inside a line, and as 64
hexadecimal digits inside a longer run of them; a run is also tried as the seed
of the set of a seen kit (`<run>/kit-<n>`). `history_problems` reads every blob
of the history the same way: a seed once committed stays public.

The kits and the freeze are written once with the seed (review N5 of read-1e,
issue #52): every round the exam's job writes from one seed has the same kits;
the kits of two seeds are other kits, and a sealed seed is no other seed of the
index (the kit seeds `<seed>/kit-<n>` do not depend on the split); a sealed seed
serves one freeze, which one seed serves, and the job runs a freeze once
(`specfirst.exam.job`). So the kit sets of any two rounds of a unit and split are
equal or share no kit, with no ledger beside the sealed seeds.

An age file is random by design (a new file key for each encryption): it is
written once, never rebuilt and never compared (R4 holds for what is compared).

The encryption is pyrage, the Python binding of rage (MIT; env/requirements.lock).
"""

from __future__ import annotations

import hashlib
import os
import re
from collections.abc import Iterable, Mapping
from pathlib import Path

import yaml

from specfirst.score.roundcheck import FREEZE

FOLDER = "kits/seeds"
INDEX = f"{FOLDER}/seeds.yaml"
README = f"{FOLDER}/README.md"
SUFFIX = ".age"
FORMAT = 1
KEY_VARIABLE = "SPECFIRST_SEED_KEY"
SPLITS = ("dev", "test", "sealed")
NAME = re.compile(r"^[a-z][a-z0-9-]{0,39}$")
HEX = re.compile(r"^[0-9a-f]{64}$")
_BECH32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
RECIPIENT = re.compile(rf"^age1[{_BECH32}]{{58}}$")
IDENTITY = re.compile(rf"AGE-SECRET-KEY-1[{_BECH32.upper()}]{{58}}")
ARMOR_BEGIN = "-----BEGIN AGE ENCRYPTED FILE-----"
ARMOR_END = "-----END AGE ENCRYPTED FILE-----"
TOP_KEYS = ("format", "recipient", "seeds")
SEED_KEYS = ("split", "sha256", "kits", "freeze")
MAX_KITS = 50
# A dev, test or sealed round record has at least 5 kits on each line (ADR-039,
# decision 7): an exam of fewer kits could not be recorded.
MIN_KITS = 5
# A freeze tag is the form a round record takes (ADR-039): one constant, so that every
# tag a seed serves can be recorded.
TAG = FREEZE
TAG_WORDS = "a tag: lower case letters, digits and . _ -, from a letter"
# A seed of the exam: 64 hexadecimal digits on one line (`secrets.token_hex(32)`), which
# the plaintext check finds inside any line, glued to any other characters (HEX_RUN).
SEED_FORM = re.compile(r"[0-9a-f]{64}\n?")
# The candidates of the plaintext check inside a line, and the kits of a set tried for
# the seed of a seen kit (as #47's check tries them, score.roundcheck.SEED_KITS).
RUN = re.compile(rb"[A-Za-z0-9_-]{32,}")
HEX_RUN = re.compile(rb"[0-9a-f]{64,}")
SEED_HEX = 64
SET_KITS = 200

HEADER = """\
# The seeds of the exam (issue #57; docs/decisions/ADR-041.md; specfirst.exam.seeds).
# Each <name>.age beside this file is a seed file encrypted to `recipient`; its
# plaintext SHA-256 is given here. The private key is in the Actions secret
# SPECFIRST_SEED_KEY of the protected environment `exam`, never on the machine the
# agents use.
# Written by `specfirst exam recipient` and `specfirst exam encrypt` (docs/exam.md).
"""


class SealError(ValueError):
    """A seed that cannot be encrypted, found or opened as asked."""


def digest(text: str) -> str:
    """The SHA-256 of a seed, as gen.rng.seed_sha256 gives it."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load(root: Path) -> dict:
    """The index: {format, recipient, seeds}; an empty one when the file is missing."""
    path = root / INDEX
    if not path.is_file():
        return {"format": FORMAT, "recipient": None, "seeds": {}}
    raw = yaml.safe_load(path.read_text(encoding="ascii"))
    if not isinstance(raw, dict):
        raise SealError(f"{INDEX} is not a mapping")
    return raw


def write(root: Path, index: Mapping) -> Path:
    path = root / INDEX
    path.parent.mkdir(parents=True, exist_ok=True)
    body = {"format": FORMAT, "recipient": index.get("recipient"),
            "seeds": {name: {key: index["seeds"][name][key] for key in SEED_KEYS}
                      for name in sorted(index.get("seeds") or {})}}
    path.write_text(HEADER + yaml.safe_dump(body, sort_keys=False), encoding="ascii",
                    newline="\n")
    return path


def kits_problems(split: str, kits: object) -> list[str]:
    """Why `kits` is not the kits of a seed of `split`: numbers 1 to MAX_KITS, each once,
    at least MIN_KITS, sorted, and for a dev or test seed each of its split by the
    split plan (`gen.kits.SPLIT_PLAN`: the units train on train kits)."""
    from specfirst.gen import kits as genkits

    if not isinstance(kits, list) or not all(type(n) is int for n in kits) or (
            len(set(kits)) != len(kits)) or not all(1 <= n <= MAX_KITS for n in kits):
        return [f"the kits are numbers 1 to {MAX_KITS}, each once"]
    found = []
    if len(kits) < MIN_KITS:
        found.append(f"an exam takes at least {MIN_KITS} kits")
    if kits != sorted(kits):
        found.append("the kits are sorted")
    if split in ("dev", "test"):
        found += [f"kit {n} of the set is a {genkits.split_of(n)} kit, not a {split} kit"
                  for n in kits if genkits.split_of(n) != split]
    return found


def freeze_problems(split: str, freeze: object) -> list[str]:
    if split == "sealed":
        if not isinstance(freeze, str) or not TAG.match(freeze):
            return [f"a sealed seed names the one freeze it serves ({TAG_WORDS})"]
        return []
    return [] if freeze is None else [f"a {split} seed serves no freeze"]


def parse_kits(text: str) -> list[int]:
    """The kit numbers of `--kits "N ..."`, sorted (checked by `kits_problems`)."""
    try:
        return sorted(int(word) for word in str(text).replace(",", " ").split())
    except ValueError as error:
        raise SealError(f"the kits are numbers 1 to {MAX_KITS}, each once") from error


def _index_problems(index: Mapping) -> list[str]:
    problems = []
    unknown = sorted(set(index) - set(TOP_KEYS))
    if unknown:
        problems.append(f"{INDEX}: unknown keys {', '.join(map(str, unknown))}")
    if index.get("format") != FORMAT:
        problems.append(f"{INDEX}: format is {index.get('format')!r}, not {FORMAT}")
    recipient = index.get("recipient")
    if recipient is not None and not RECIPIENT.match(str(recipient)):
        problems.append(f"{INDEX}: the recipient is not an age public key (age1...)")
    seeds = index.get("seeds")
    if not isinstance(seeds, dict):
        return problems + [f"{INDEX}: seeds is not a mapping"]
    if seeds and recipient is None:
        problems.append(f"{INDEX}: seeds without a recipient")
    pairs = {}
    freezes: dict[str, str] = {}
    for name, entry in seeds.items():
        where = f"{INDEX}: seed {name!r}"
        if not isinstance(name, str) or not NAME.match(name):
            problems.append(f"{where}: a name is lower case letters, digits and dashes")
            continue
        if not isinstance(entry, dict) or sorted(entry) != sorted(SEED_KEYS):
            problems.append(f"{where}: keys are {', '.join(SEED_KEYS)}")
            continue
        if entry["split"] not in SPLITS:
            problems.append(f"{where}: split {entry['split']!r} is not one of "
                            f"{', '.join(SPLITS)}")
        if not HEX.match(str(entry["sha256"])):
            problems.append(f"{where}: sha256 is not 64 hexadecimal digits")
        pair = (entry["sha256"], entry["split"])
        if pair in pairs:
            problems.append(f"{where}: the same seed and split as {pairs[pair]!r}")
        pairs[pair] = name
        problems += [f"{where}: {line}" for line in kits_problems(entry["split"], entry["kits"])]
        problems += [f"{where}: {line}" for line in freeze_problems(entry["split"],
                                                                    entry["freeze"])]
        if entry["split"] == "sealed" and isinstance(entry["freeze"], str):
            if entry["freeze"] in freezes:
                problems.append(f"{where}: its freeze is served by {freezes[entry['freeze']]!r}"
                                " already; a freeze has one sealed seed")
            freezes.setdefault(entry["freeze"], name)
    # A kit's seed is `<seed>/kit-<n>` whatever the split: one seed as a sealed seed and
    # under another name would run that set's train or dev kits as sealed kits.
    by_seed: dict[str, list[tuple[str, object]]] = {}
    for name, entry in seeds.items():
        if isinstance(name, str) and isinstance(entry, dict) and "sha256" in entry:
            by_seed.setdefault(str(entry["sha256"]), []).append((name, entry.get("split")))
    for names in by_seed.values():
        if len(names) > 1 and any(split == "sealed" for _, split in names):
            problems.append(f"{INDEX}: the seeds {', '.join(repr(n) for n, _ in sorted(names))} "
                            "are one seed; a sealed seed is no other seed of the index")
    return problems


def seen_hashes(root: Path) -> set[str]:
    """The SHA-256 of the seed of every seen kit (#37, kits/seen.yaml)."""
    from specfirst.gen import splits

    return {value for value in (str(row.get("kit")) for row in splits.load(root))
            if HEX.match(value)}


def secret_hashes(root: Path, index: Mapping | None = None) -> set[str]:
    """The SHA-256 of every seed of the index and of every seen kit's seed (#37)."""
    index = load(root) if index is None else index
    hashes = {str(entry.get("sha256")) for entry in (index.get("seeds") or {}).values()
              if isinstance(entry, dict)}
    return {value for value in hashes if HEX.match(value)} | seen_hashes(root)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def candidates(data: bytes) -> tuple[set[bytes], set[bytes]]:
    """What the plaintext check hashes in a file: the file and each line, whole and
    stripped, with and without a line end; and the runs inside the lines (RUN, and each
    SEED_HEX hexadecimal digits of a longer HEX_RUN), with and without a line end. A
    kit's seed is `<seed>/kit-<n>`, with a seed file's line end inside it."""
    whole = {data, data.rstrip(b"\r\n"), data.strip()}
    runs: set[bytes] = set()
    for line in data.splitlines():
        whole |= {line, line + b"\n", line.strip(), line.strip() + b"\n"}
        runs |= set(RUN.findall(line))
        for run in HEX_RUN.findall(line):
            runs |= {run[start:start + SEED_HEX] for start in range(len(run) - SEED_HEX + 1)}
    return whole, runs | {run + b"\n" for run in runs}


# What `gen.kits.kit_seed` adds to a seed for kit n (a unit test holds the two equal).
KIT_SUFFIXES = tuple(f"/kit-{number}".encode("ascii") for number in range(1, SET_KITS + 1))


def _seeds_a_seen_kit(run: bytes, seen: set[str]) -> bool:
    """Whether `run` is the seed of the set of a seen kit: `<run>/kit-<n>` hashes to it.
    The run is hashed once and each suffix on a copy: every run of every blob of the
    history is tried, SET_KITS times, once the seen list has a row."""
    start = hashlib.sha256(run)
    for suffix in KIT_SUFFIXES:
        each = start.copy()
        each.update(suffix)
        if each.hexdigest() in seen:
            return True
    return False


def _scan(items: Iterable[tuple[str, bytes]], hashes: set[str], seen: set[str]) -> list[str]:
    """Problems of the files `items` (name, bytes): a private key, a seed in plaintext."""
    problems = []
    tried: dict[bytes, bool] = {}
    for name, data in items:
        if IDENTITY.search(data.decode("ascii", "replace")):
            problems.append(f"{name}: holds a private age key")
        if not hashes:
            continue
        whole, runs = candidates(data)
        found = any(_sha(item) in hashes for item in whole | runs)
        for run in sorted(runs) if seen and not found else ():
            if run not in tried:
                tried[run] = _seeds_a_seen_kit(run, seen)
            if tried[run]:
                found = True
                break
        if found:
            problems.append(f"{name}: holds a seed in plaintext")
    return problems


def _plaintext_problems(root: Path, names: Iterable[str], hashes: set[str],
                        seen: set[str] | None = None) -> list[str]:
    """Files that hold a seed in plaintext (`candidates`), or a private key."""
    def files():
        for name in names:
            if (root / name).is_file():
                yield name, (root / name).read_bytes()
    return _scan(files(), hashes, seen or set())


def history_problems(root: Path) -> tuple[list[str], int]:
    """The plaintext check on every blob of the history of every ref, and the number of
    blobs read: a seed or a key committed once is public, even when a later commit
    removed it."""
    import subprocess

    from specfirst.paths import git_env

    env = {**os.environ, **git_env(root)}
    shallow = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=root,
                             capture_output=True, env=env, check=False)
    if shallow.stdout.strip() != b"false":
        return ["history: a shallow clone, or not a repository: the history is not all "
                "here (a checkout with `fetch-depth: 0`)"], 0
    listed = subprocess.run(["git", "rev-list", "--objects", "--all"], cwd=root,
                            capture_output=True, env=env, check=False)
    if listed.returncode != 0:
        return [f"history: git rev-list failed: "
                f"{listed.stderr.decode('utf-8', 'replace').strip()}"], 0
    paths: dict[str, str] = {}
    for line in listed.stdout.decode("utf-8", "surrogateescape").splitlines():
        sha, _, path = line.partition(" ")
        if path:
            paths.setdefault(sha, path)
    asked = "".join(f"{sha}\n" for sha in sorted(paths)).encode("ascii")
    kinds = subprocess.run(["git", "cat-file", "--batch-check=%(objectname) %(objecttype)"],
                           cwd=root, input=asked, capture_output=True, env=env, check=False)
    blobs = [sha for sha, kind in (line.split() for line in kinds.stdout.decode(
        "ascii").splitlines()) if kind == "blob"]
    read = subprocess.run(["git", "cat-file", "--batch"], cwd=root, capture_output=True,
                          input="".join(f"{sha}\n" for sha in blobs).encode("ascii"),
                          env=env, check=False)
    if kinds.returncode != 0 or read.returncode != 0:
        return ["history: git cat-file failed"], 0

    def items():
        data, at = read.stdout, 0
        while at < len(data):
            end = data.index(b"\n", at)
            sha, _, size = data[at:end].decode("ascii").split(" ")
            body = data[end + 1:end + 1 + int(size)]
            at = end + 1 + int(size) + 1
            yield f"history: {paths[sha]} (blob {sha[:12]})", body
    try:
        index = load(root)
    except (SealError, OSError, UnicodeDecodeError, yaml.YAMLError):
        index = {}
    return _scan(items(), secret_hashes(root, index), seen_hashes(root)), len(blobs)


def problems(root: Path, names: Iterable[str] | None = None) -> list[str]:
    """Why kits/seeds/ or the maintained files `names` (default: those of git) break
    the rules of this module."""
    try:
        index = load(root)
    except (SealError, OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        return [f"{INDEX}: {error}"]
    found = _index_problems(index)
    seeds = index.get("seeds") if isinstance(index.get("seeds"), dict) else {}
    folder = root / FOLDER
    expected = {"README.md", "seeds.yaml"} | {f"{name}{SUFFIX}" for name in seeds}
    present = {path.name for path in folder.iterdir()} if folder.is_dir() else set()
    for extra in sorted(present - expected):
        found.append(f"{FOLDER}/{extra}: a file the index does not list")
    for name in sorted(seeds):
        file = folder / f"{name}{SUFFIX}"
        if not file.is_file():
            found.append(f"{FOLDER}/{name}{SUFFIX}: missing")
            continue
        text = file.read_bytes().decode("ascii", "replace")
        if not (text.startswith(ARMOR_BEGIN + "\n") and text.rstrip("\n").endswith(ARMOR_END)):
            found.append(f"{FOLDER}/{name}{SUFFIX}: not an ASCII armored age file")
    if names is None:
        from specfirst.asciicheck import maintained_files

        names = maintained_files(root)
    found += _plaintext_problems(root, names, secret_hashes(root, index), seen_hashes(root))
    return found


def recipient_of(index: Mapping) -> str:
    recipient = index.get("recipient")
    if recipient is None:
        raise SealError(f"{INDEX} names no recipient: the owner has not made the key pair "
                        "yet (docs/exam.md, step 1)")
    if not RECIPIENT.match(str(recipient)):
        raise SealError(f"{INDEX}: the recipient is not an age public key")
    return str(recipient)


def set_recipient(root: Path, recipient: str) -> Path:
    """Write the public key into the index; refused once a recipient is there."""
    recipient = recipient.strip()
    if not RECIPIENT.match(recipient):
        raise SealError("the recipient is not an age public key (age1 and 58 characters)")
    index = load(root)
    if index.get("recipient") not in (None, recipient):
        raise SealError(f"{INDEX} has a recipient already; a new key is a decision of its "
                        "own (ADR), and every seed is encrypted again")
    index["recipient"] = recipient
    index.setdefault("seeds", {})
    return write(root, index)


def keygen(out: Path) -> str:
    """Write a new private key into `out` (a new file, outside every checkout, mode 600)
    and return its public key. The private key is never printed."""
    from pyrage import x25519

    from specfirst.gen.command import outside_checkouts

    out = Path(out).expanduser().resolve()
    outside_checkouts(out)
    if out.exists():
        raise SealError(f"{out} exists; a key file is never overwritten")
    identity = x25519.Identity.generate()
    descriptor = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="ascii", newline="\n") as handle:
        handle.write(str(identity) + "\n")
    return str(identity.to_public())


def new_seed() -> str:
    """A new seed, in memory: 64 hexadecimal digits (256 bits) from `secrets`, and a
    line end, as splits.SEED_COMMAND writes one. Random by design: a seed is a secret."""
    import secrets

    return secrets.token_hex(32) + "\n"


def encrypt(root: Path, name: str, split: str, seed_file: str | None, kits: list[int],
            freeze: str | None = None, new: bool = False) -> dict:
    """Encrypt a seed into kits/seeds/<name>.age and list it with the kits the exam runs
    and, for a sealed seed, its freeze: a new seed made in memory (`new`), so that no
    plaintext of it is ever written, or a seed file outside every checkout. A name is
    never written twice: a changed seed, other kits or another freeze is a new name.
    The index with the new seed is held to every rule of `_index_problems` first."""
    import pyrage
    from pyrage import x25519

    from specfirst.gen import splits
    from specfirst.gen.command import SeedError, read_seed

    if new == (seed_file is not None):
        raise SealError("give a new seed (--new) or a seed file (--seed-file), one of them")
    if not NAME.match(name):
        raise SealError("a name is lower case letters, digits and dashes")
    if split not in SPLITS:
        raise SealError(f"a split is one of {', '.join(SPLITS)}")
    wrong = kits_problems(split, kits) + freeze_problems(split, freeze)
    if wrong:
        raise SealError("; ".join(wrong))
    index = load(root)
    recipient = x25519.Recipient.from_str(recipient_of(index))
    seeds = dict(index.get("seeds") or {})
    if name in seeds or (root / FOLDER / f"{name}{SUFFIX}").exists():
        raise SealError(f"the seed {name!r} exists; a seed never changes, a new one is a "
                        "new name")
    served = [other for other, entry in seeds.items()
              if freeze is not None and isinstance(entry, dict) and entry.get("freeze") == freeze]
    if served:
        raise SealError(f"the freeze {freeze} is served by the seed {served[0]!r} already; a "
                        "freeze has one sealed seed")
    if new:
        text = new_seed()
    else:
        assert seed_file is not None
        if seed_file.endswith(SUFFIX):
            raise SealError("give the plaintext seed file, not an encrypted one")
        try:
            text = read_seed(root, None, seed_file)
        except SeedError as error:
            raise SealError(str(error)) from error
    if len(text.strip()) < splits.MIN_SEED:
        raise SealError(f"the seed file holds fewer than {splits.MIN_SEED} characters: a "
                        "dev, test or sealed seed holds at least 128 bits of randomness. "
                        "Make one with: " + splits.SEED_COMMAND)
    if not SEED_FORM.fullmatch(text):
        raise SealError("a seed of the exam is 64 hexadecimal digits on one line, which the "
                        "plaintext check finds inside any line (`--new` makes one; so does: "
                        + splits.SEED_COMMAND + ")")
    entry = {"split": split, "sha256": digest(text), "kits": list(kits), "freeze": freeze}
    same = sorted(other for other, item in seeds.items() if isinstance(item, dict)
                  and item.get("sha256") == entry["sha256"]
                  and "sealed" in (split, item.get("split")))
    if same:
        raise SealError(f"the seed is the seed {same[0]!r} already; a sealed seed is no other "
                        "seed of the index (a kit's seed does not depend on the split)")
    before = set(_index_problems(index))
    after = [line for line in _index_problems({**index, "seeds": {**seeds, name: entry}})
             if line not in before]
    if after:
        raise SealError("; ".join(after))
    sealed = pyrage.encrypt(text.encode("ascii"), [recipient], armored=True)
    target = root / FOLDER / f"{name}{SUFFIX}"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(sealed)
    seeds[name] = entry
    index["seeds"] = seeds
    write(root, index)
    return {"name": name, **seeds[name]}


def _identity(environ: Mapping[str, str]):
    from pyrage import IdentityError, x25519

    value = environ.get(KEY_VARIABLE, "").strip()
    if not value:
        raise SealError(f"the key of the exam is not here: {KEY_VARIABLE} is unset. In "
                        "the workflow it is the secret of the protected environment "
                        "`exam` (docs/exam.md, steps 1 to 3)")
    if not IDENTITY.fullmatch(value):
        raise SealError(f"{KEY_VARIABLE} is not an age private key")
    try:
        return x25519.Identity.from_str(value)
    except (IdentityError, ValueError) as error:
        raise SealError(f"{KEY_VARIABLE} is not an age private key") from error


def entry_of(root: Path, name: str) -> dict:
    seeds = load(root).get("seeds") or {}
    if name not in seeds:
        raise SealError(f"{INDEX} lists no seed {name!r}")
    return dict(seeds[name])


def open_seed(root: Path, name: str, environ: Mapping[str, str] | None = None) -> str:
    """The plaintext of kits/seeds/<name>.age, decrypted in memory with the key in
    SPECFIRST_SEED_KEY and held to the SHA-256 of the index."""
    import pyrage

    environ = os.environ if environ is None else environ
    entry = entry_of(root, name)
    identity = _identity(environ)
    sealed = (root / FOLDER / f"{name}{SUFFIX}").read_bytes()
    try:
        plain = pyrage.decrypt(sealed, [identity])
    except pyrage.DecryptError as error:
        raise SealError(f"{name}{SUFFIX} does not open with the key in {KEY_VARIABLE}") \
            from error
    try:
        text = plain.decode("ascii")
    except UnicodeDecodeError as error:
        raise SealError(f"the seed {name!r} is not ASCII text") from error
    if digest(text) != entry["sha256"]:
        raise SealError(f"the seed {name!r} is not the one of {INDEX} (SHA-256 differs)")
    return text


def name_of_file(root: Path, path: Path) -> str:
    """The name of the seed whose encrypted file is `path` (it lies in kits/seeds/)."""
    path = Path(path).expanduser().resolve()
    if path.parent != (root / FOLDER).resolve() or path.suffix != SUFFIX:
        raise SealError(f"an encrypted seed is a file {FOLDER}/<name>{SUFFIX} of this "
                        "checkout")
    return path.stem


def mask_lines(text: str, environ: Mapping[str, str] | None = None) -> list[str]:
    """The workflow commands that mask each line of a secret in an Actions log; none
    outside Actions, where such a line would print the secret."""
    environ = os.environ if environ is None else environ
    if environ.get("GITHUB_ACTIONS") != "true":
        return []
    return [f"::add-mask::{line.strip()}" for line in text.splitlines() if line.strip()]


def lines(root: Path, history: bool = False) -> list[str]:
    """The index in counts, then the problems, then ok; with `history`, every blob of the
    history read too (`history_problems`)."""
    found = problems(root)
    read = None
    if history:
        old, read = history_problems(root)
        found += old
    try:
        index = load(root)
    except (SealError, OSError, UnicodeDecodeError, yaml.YAMLError):
        index = {}
    seeds = index.get("seeds") if isinstance(index.get("seeds"), dict) else {}
    by_split = {split: sum(1 for entry in seeds.values()
                           if isinstance(entry, dict) and entry.get("split") == split)
                for split in SPLITS}
    out = [f"seeds: {len(seeds)} encrypted ("
           + ", ".join(f"{split} {count}" for split, count in by_split.items()) + "); "
           + ("a recipient" if index.get("recipient") else "no recipient yet")]
    if read is not None:
        out.append(f"seeds: the history: {read} blobs read")
    out += found
    out.append("seeds: " + ("ok" if not found else "FAILED"))
    return out
