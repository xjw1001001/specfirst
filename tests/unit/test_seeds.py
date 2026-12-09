"""Seed files encrypted to the key of the exam (issue #57; docs/decisions/ADR-041.md).

Every key here is a throwaway key made by the test: the key of the exam is the
owner's, and no test or gate sees it.
"""

from __future__ import annotations

import hashlib
import os
import stat
import subprocess
from pathlib import Path

import pytest
import yaml
from pyrage import x25519

from specfirst import kit as kits_of_data
from specfirst.exam import seeds
from specfirst.gen import splits
from specfirst.gen.command import SeedError, read_seed
from specfirst.gen.rng import seed_sha256
from specfirst.paths import repo_root

# A seed of the exam: 64 hexadecimal digits on one line (seeds.SEED_FORM).
SEED = "9a8b7c6d5e4f30211203f4e5d6c7b8a9" "0123456789abcdef0123456789abcdef\n"
HEX_SEED = hashlib.sha256(b"test_seeds: a seed of 64 hexadecimal digits").hexdigest() + "\n"
OTHER = hashlib.sha256(b"test_seeds: the seed of a seen kit only").hexdigest()
DEV_KITS = [5, 6, 7, 15, 16]  # dev kits of a set by the split plan
TEST_KITS = [8, 9, 10, 18, 19]


def _root(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    """A checkout with an empty seed index and a throwaway key: (root, environment)."""
    root = tmp_path / "checkout"
    (root / "kits/seeds").mkdir(parents=True)
    (root / seeds.README).write_text("# seeds\n", encoding="ascii")
    identity = x25519.Identity.generate()
    seeds.write(root, {"recipient": None, "seeds": {}})
    seeds.set_recipient(root, str(identity.to_public()))
    return root, {seeds.KEY_VARIABLE: str(identity)}


def _seed_file(tmp_path: Path, text: str = SEED) -> Path:
    path = tmp_path / "outside" / "dev.seed"
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding="ascii")
    return path


def _sealed(tmp_path: Path, name: str = "dev", split: str = "dev"):
    root, environ = _root(tmp_path)
    seeds.encrypt(root, name, split, str(_seed_file(tmp_path)), DEV_KITS)
    return root, environ


def _names(root: Path) -> list[str]:
    return sorted(str(path.relative_to(root)).replace("\\", "/")
                  for path in root.rglob("*") if path.is_file())


def test_a_seed_is_encrypted_armored_and_opens_only_with_its_key(tmp_path):
    root, environ = _sealed(tmp_path)
    sealed = (root / "kits/seeds/dev.age").read_text(encoding="ascii")
    assert sealed.startswith(seeds.ARMOR_BEGIN) and SEED.strip() not in sealed
    entry = seeds.load(root)["seeds"]["dev"]
    assert entry == {"split": "dev", "sha256": seed_sha256(SEED), "kits": DEV_KITS,
                     "freeze": None}
    assert seeds.open_seed(root, "dev", environ) == SEED
    assert seeds.problems(root, _names(root)) == []
    other = {seeds.KEY_VARIABLE: str(x25519.Identity.generate())}
    with pytest.raises(seeds.SealError, match="does not open"):
        seeds.open_seed(root, "dev", other)


def test_without_the_key_the_message_says_where_the_key_lives(tmp_path):
    root, _ = _sealed(tmp_path)
    with pytest.raises(seeds.SealError, match="SPECFIRST_SEED_KEY is unset.*`exam`"):
        seeds.open_seed(root, "dev", {})
    with pytest.raises(seeds.SealError, match="not an age private key") as caught:
        seeds.open_seed(root, "dev", {seeds.KEY_VARIABLE: "not-a-key"})
    assert "not-a-key" not in str(caught.value)


@pytest.mark.parametrize("around", [("", "\n"), ("", "\r\n"), ("", "\n\n"), ("  ", " \n")])
def test_a_key_pasted_with_a_line_end_opens_the_seed(tmp_path, around):
    """Review P5-N4 of exam-2: the secret may hold the key file's line end, or the
    blanks of a paste (docs/exam.md, step 3); the job strips them."""
    root, environ = _sealed(tmp_path)
    key = environ[seeds.KEY_VARIABLE]
    assert seeds.open_seed(root, "dev", {seeds.KEY_VARIABLE: around[0] + key + around[1]}) \
        == seeds.open_seed(root, "dev", environ)


def test_a_seed_whose_hash_is_not_the_index_is_refused(tmp_path):
    root, environ = _sealed(tmp_path)
    index = seeds.load(root)
    index["seeds"]["dev"]["sha256"] = "0" * 64
    seeds.write(root, index)
    with pytest.raises(seeds.SealError, match="SHA-256 differs"):
        seeds.open_seed(root, "dev", environ)


def test_read_seed_opens_an_encrypted_seed_of_the_checkout(tmp_path, monkeypatch):
    root, environ = _sealed(tmp_path)
    monkeypatch.setenv(seeds.KEY_VARIABLE, environ[seeds.KEY_VARIABLE])
    assert read_seed(root, None, str(root / "kits/seeds/dev.age")) == SEED
    stray = tmp_path / "elsewhere.age"
    stray.write_bytes((root / "kits/seeds/dev.age").read_bytes())
    with pytest.raises(SeedError, match="kits/seeds/<name>.age"):
        read_seed(root, None, str(stray))
    monkeypatch.delenv(seeds.KEY_VARIABLE)
    with pytest.raises(SeedError, match="unset"):
        read_seed(root, None, str(root / "kits/seeds/dev.age"))


def test_a_name_is_written_once_and_a_plain_seed_stays_outside_the_checkout(tmp_path):
    root, _ = _sealed(tmp_path)
    with pytest.raises(seeds.SealError, match="never changes"):
        seeds.encrypt(root, "dev", "dev", str(_seed_file(tmp_path, "another\n")), DEV_KITS)
    inside = root / "plain.seed"
    inside.write_text("inside\n", encoding="ascii")
    with pytest.raises(seeds.SealError, match="inside the checkout"):
        seeds.encrypt(root, "test", "test", str(inside), TEST_KITS)
    with pytest.raises(seeds.SealError, match="a split is one of"):
        seeds.encrypt(root, "x", "train", str(_seed_file(tmp_path)), DEV_KITS)
    with pytest.raises(seeds.SealError, match="has a recipient already"):
        seeds.set_recipient(root, str(x25519.Identity.generate().to_public()))


def test_a_seed_of_fewer_than_32_characters_is_not_encrypted(tmp_path):
    root, _ = _root(tmp_path)
    with pytest.raises(seeds.SealError, match="at least 128 bits of randomness"):
        seeds.encrypt(root, "dev", "dev", str(_seed_file(tmp_path, "gen-2a\n")), DEV_KITS)
    assert seeds.load(root)["seeds"] == {}


@pytest.mark.parametrize("split, kits, freeze, expected", [
    ("dev", [5, 6, 7, 15], None, "an exam takes at least 5 kits"),
    ("dev", [2, 5, 6, 7, 15], None, "kit 2 of the set is a train kit, not a dev kit"),
    ("test", [5, 8, 9, 10, 18], None, "kit 5 of the set is a dev kit, not a test kit"),
    ("dev", [5, 6, 7, 15, 51], None, "the kits are numbers 1 to 50, each once"),
    ("dev", [5, 5, 6, 7, 15], None, "the kits are numbers 1 to 50, each once"),
    ("dev", [6, 5, 7, 15, 16], None, "the kits are sorted"),
    ("dev", DEV_KITS, "catalog-4-freeze", "a dev seed serves no freeze"),
    ("sealed", [1, 2, 3, 4, 5], None, "a sealed seed names the one freeze it serves"),
    ("sealed", [1, 2, 3, 4, 5], "bad tag!", "a sealed seed names the one freeze it serves"),
    # Review F1 of exam-2: a tag the round record refuses is refused here first.
    ("sealed", [1, 2, 3, 4, 5], "catalog@4", "a sealed seed names the one freeze it serves"),
    ("sealed", [1, 2, 3, 4, 5], "Catalog-4", "a sealed seed names the one freeze it serves"),
    ("sealed", [1, 2, 3, 4, 5], "4-freeze", "a sealed seed names the one freeze it serves"),
])
def test_the_kits_and_the_freeze_of_a_seed_are_checked_before_it_is_written(
        tmp_path, split, kits, freeze, expected):
    """Review N5 of read-1e: the kits of a seed and the freeze of a sealed seed are
    written once with it, so the kit sets of two rounds are equal or share no kit."""
    root, _ = _root(tmp_path)
    with pytest.raises(seeds.SealError, match=expected):
        seeds.encrypt(root, "a-seed", split, str(_seed_file(tmp_path)), kits, freeze)
    assert seeds.load(root)["seeds"] == {}


def test_a_freeze_has_one_sealed_seed(tmp_path):
    root, environ = _root(tmp_path)
    made = seeds.encrypt(root, "sealed-a", "sealed", str(_seed_file(tmp_path)),
                         [1, 2, 3, 4, 5], "catalog-4-freeze")
    assert made["kits"] == [1, 2, 3, 4, 5] and made["freeze"] == "catalog-4-freeze"
    other = _seed_file(tmp_path, SEED.replace("9a8b", "1a2b"))
    with pytest.raises(seeds.SealError, match="served by the seed 'sealed-a' already"):
        seeds.encrypt(root, "sealed-b", "sealed", str(other), [6, 7, 8, 9, 10],
                      "catalog-4-freeze")
    seeds.encrypt(root, "sealed-b", "sealed", str(other), [6, 7, 8, 9, 10],
                  "catalog-5-freeze")
    assert seeds.problems(root, _names(root)) == []
    assert seeds.parse_kits("16, 15 5 6 7") == [5, 6, 7, 15, 16]
    with pytest.raises(seeds.SealError, match="numbers 1 to 50"):
        seeds.parse_kits("five")


def test_a_freeze_tag_is_one_a_round_record_takes():
    """Review F1 of exam-2: a sealed seed's tag ends in the round record's
    `conditions.freeze`, whose form the content check holds (ADR-039)."""
    import inspect

    from specfirst.score import roundcheck

    # One constant, not a copy (review P3-N3: `re` caches compiled patterns, so a copy of
    # the pattern would be the same object too).
    source = inspect.getsource(seeds)
    assert "from specfirst.score.roundcheck import FREEZE\n" in source
    assert "\nTAG = FREEZE\n" in source and seeds.TAG is roundcheck.FREEZE
    for tag in ("catalog-4", "catalog4.freeze_1", "f"):
        assert seeds.freeze_problems("sealed", tag) == []
        assert roundcheck.FREEZE.match(tag)


@pytest.mark.parametrize("first, second", [("dev", "sealed"), ("sealed", "test"),
                                           ("sealed", "sealed")])
def test_a_sealed_seed_is_no_other_seed_of_the_index(tmp_path, first, second):
    """Review F4 of exam-2: a kit's seed is `<seed>/kit-<n>` whatever the split, so one
    seed under a sealed name and another would run train or dev kits as sealed ones."""
    root, _ = _root(tmp_path)
    kits = {"dev": DEV_KITS, "test": TEST_KITS, "sealed": [1, 2, 3, 4, 5]}
    seeds.encrypt(root, "one", first, str(_seed_file(tmp_path)), kits[first],
                  "catalog-4" if first == "sealed" else None)
    with pytest.raises(seeds.SealError, match="is the seed 'one' already"):
        seeds.encrypt(root, "two", second, str(_seed_file(tmp_path)), kits[second],
                      "catalog-5" if second == "sealed" else None)
    assert sorted(seeds.load(root)["seeds"]) == ["one"]


@pytest.mark.parametrize("text", [
    "a seed of more than thirty-two characters, with spaces\n",
    "9a8b7c6d5e4f30211203f4e5d6c7b8a9\n9a8b7c6d5e4f30211203f4e5d6c7b8a9\n",
    "9a8b7c6d5e4f30211203f4e5d6c7b8a9.dots\n",
    "9a8b7c6d5e4f30211203f4e5d6c7b8a9-an-exam-seed-of-a-test\n",
    "9A8B7C6D5E4F30211203F4E5D6C7B8A90123456789ABCDEF0123456789ABCDEF\n",
    "9a8b7c6d5e4f30211203f4e5d6c7b8a90123456789abcdef0123456789abcdef00\n",
])
def test_a_seed_the_check_could_not_find_inside_a_line_is_not_encrypted(tmp_path, text):
    """Reviews P2-N2 and P3-N4 of exam-2: the plaintext check finds a seed of 64
    hexadecimal digits inside any line, glued to any other characters; a seed of
    another form, or of two lines, is refused."""
    root, _ = _root(tmp_path)
    with pytest.raises(seeds.SealError, match="64 hexadecimal digits on one line"):
        seeds.encrypt(root, "dev", "dev", str(_seed_file(tmp_path, text)), DEV_KITS)
    assert seeds.load(root)["seeds"] == {}


def test_a_new_seed_is_made_in_memory_and_never_written_in_plaintext(tmp_path):
    """Review F3 of exam-2: `encrypt --new` leaves no plaintext seed on the machine."""
    root, environ = _root(tmp_path)
    before = sorted(path for path in tmp_path.rglob("*") if path.is_file())
    made = seeds.encrypt(root, "fresh", "sealed", None, [1, 2, 3, 4, 5], "catalog-4",
                         new=True)
    seed = seeds.open_seed(root, "fresh", environ)
    assert len(seed) == 65 and seed.endswith("\n") and seeds.HEX.match(seed.strip())
    assert made["sha256"] == seed_sha256(seed)
    after = sorted(path for path in tmp_path.rglob("*") if path.is_file())
    assert [path.name for path in after if path not in before] == ["fresh.age"]
    assert not any(seed.strip().encode() in path.read_bytes() for path in after)
    for seed_file, new in ((None, False), (str(_seed_file(tmp_path)), True)):
        with pytest.raises(seeds.SealError, match="one of them"):
            seeds.encrypt(root, "other", "dev", seed_file, DEV_KITS, new=new)


def _git(root: Path, *words: str) -> None:
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update({"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "test@example.invalid",
                "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "test@example.invalid",
                "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
    subprocess.run(["git", *words], cwd=root, env=env, check=True, capture_output=True)


def test_the_suffixes_of_a_kit_seed_are_those_of_the_generator():
    from specfirst.gen import kits as genkits

    assert len(seeds.KIT_SUFFIXES) == seeds.SET_KITS
    for number, suffix in enumerate(seeds.KIT_SUFFIXES, start=1):
        assert (b"x" + suffix).decode("ascii") == genkits.kit_seed("x", number)


def test_a_seed_committed_and_removed_is_found_in_the_history(tmp_path):
    """Review F5 of exam-2: a seed once committed is public; `exam check --history`
    reads every blob of every ref."""
    root, _ = _sealed(tmp_path)
    _git(root, "init", "-q", "-b", "main")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "seeds")
    assert seeds.history_problems(root)[0] == []
    (root / "notes.md").write_text(f'SEED = "{SEED.strip()}"\n', encoding="ascii")
    _git(root, "add", "notes.md")
    _git(root, "commit", "-q", "-m", "a seed")
    _git(root, "rm", "-q", "notes.md")
    _git(root, "commit", "-q", "-m", "removed")
    assert seeds.problems(root) == []
    found, read = seeds.history_problems(root)
    assert read >= 4 and len(found) == 1 and found[0].startswith("history: notes.md (blob ")
    assert found[0].endswith("holds a seed in plaintext") and SEED.strip() not in found[0]
    lines = seeds.lines(root, history=True)
    assert lines[1] == f"seeds: the history: {read} blobs read" and lines[-1] == "seeds: FAILED"
    # Review P2-N3: a shallow clone has not all of the history, and says so.
    _git(tmp_path, "clone", "-q", "--depth", "1", root.as_uri(), "shallow")
    found, read = seeds.history_problems(tmp_path / "shallow")
    assert read == 0 and len(found) == 1 and "a shallow clone" in found[0], found


def test_until_the_owner_made_the_key_the_folder_holds_no_seed():
    """The owner makes the key pair and encrypts the real seeds (docs/exam.md): until a
    recipient is committed, kits/seeds/ holds its README and an empty index only."""
    root = repo_root()
    index = seeds.load(root)
    if index.get("recipient") is None:
        assert index["seeds"] == {}
        assert sorted(path.name for path in (root / seeds.FOLDER).iterdir()) == [
            "README.md", "seeds.yaml"]


def test_without_a_recipient_nothing_is_encrypted(tmp_path):
    root = tmp_path / "checkout"
    (root / "kits/seeds").mkdir(parents=True)
    seeds.write(root, {"recipient": None, "seeds": {}})
    with pytest.raises(seeds.SealError, match="not made the key pair"):
        seeds.encrypt(root, "dev", "dev", str(_seed_file(tmp_path)), DEV_KITS)


def test_keygen_writes_the_private_key_alone_outside_every_checkout(tmp_path):
    out = tmp_path / "keys" / "exam.key"
    out.parent.mkdir()
    recipient = seeds.keygen(out)
    assert seeds.RECIPIENT.match(recipient)
    text = out.read_text(encoding="ascii")
    assert seeds.IDENTITY.fullmatch(text.strip())
    assert str(x25519.Identity.from_str(text.strip()).to_public()) == recipient
    assert stat.S_IMODE(out.stat().st_mode) & 0o077 == 0
    with pytest.raises(seeds.SealError, match="never overwritten"):
        seeds.keygen(out)
    checkout = tmp_path / "repo"
    (checkout / ".git").mkdir(parents=True)
    with pytest.raises(SeedError, match="inside the checkout"):
        seeds.keygen(checkout / "exam.key")


# Each plant breaks one rule of `problems`; the check must name it (R5).
def _plant_whole_copy(root, tmp_path):
    (root / "docs").mkdir()
    (root / "docs/seed.txt").write_text(SEED, encoding="ascii")
    return "docs/seed.txt: holds a seed in plaintext"


def _plant_one_line(root, tmp_path):
    (root / "notes.md").write_text("# notes\n\n" + SEED.strip() + "  \nmore\n", encoding="ascii")
    return "notes.md: holds a seed in plaintext"


def _plant_seen_kit_seed(root, tmp_path):
    kit_seed = "some-dev-seed\n/kit-6"  # the seed file's line end is inside a kit's seed
    splits.write(root, [{"kit": seed_sha256(kit_seed), "split": "dev", "unit": "u",
                         "by": "person", "read": "records", "date": "2026-12-08"}])
    (root / "kit-seed.txt").write_text(kit_seed + "\n", encoding="ascii")
    return "kit-seed.txt: holds a seed in plaintext"


def _plant_inside_a_line(root, tmp_path):
    (root / "test_x.py").write_text(f'SEED = "{SEED.strip()}"  # x\n', encoding="ascii")
    return "test_x.py: holds a seed in plaintext"


def _plant_glued(root, tmp_path):
    (root / "notes.md").write_text(f"x = seed-{SEED.strip()}xyz_more\n", encoding="ascii")
    return "notes.md: holds a seed in plaintext"


def _plant_command_line(root, tmp_path):
    (root / "notes.md").write_text(f"run --seed={SEED.strip()} --out x\n", encoding="ascii")
    return "notes.md: holds a seed in plaintext"


def _plant_hex_run(root, tmp_path):
    index = yaml.safe_load((root / seeds.INDEX).read_text(encoding="ascii"))
    index["seeds"]["test"] = {"split": "test", "sha256": seed_sha256(HEX_SEED),
                              "kits": TEST_KITS, "freeze": None}
    (root / seeds.INDEX).write_text(yaml.safe_dump(index), encoding="ascii")
    (root / "dump.txt").write_text("0x" + HEX_SEED.strip() + "beef\n", encoding="ascii")
    return "dump.txt: holds a seed in plaintext"


def _plant_seen_set_seed(root, tmp_path):
    splits.write(root, [{"kit": seed_sha256(OTHER + "\n/kit-6"), "split": "dev", "unit": "u",
                         "by": "person", "read": "records", "date": "2026-12-09"}])
    (root / "notes.md").write_text(f"specfirst gen kits --seed {OTHER} --out k\n",
                                   encoding="ascii")
    return "notes.md: holds a seed in plaintext"


def _plant_private_key(root, tmp_path):
    (root / "key.txt").write_text(str(x25519.Identity.generate()) + "\n", encoding="ascii")
    return "key.txt: holds a private age key"


def _plant_stray_file(root, tmp_path):
    (root / "kits/seeds/test.seed").write_text("x\n", encoding="ascii")
    return "kits/seeds/test.seed: a file the index does not list"


def _plant_binary(root, tmp_path):
    import pyrage

    recipient = x25519.Recipient.from_str(seeds.load(root)["recipient"])
    (root / "kits/seeds/dev.age").write_bytes(pyrage.encrypt(SEED.encode(), [recipient]))
    return "kits/seeds/dev.age: not an ASCII armored age file"


def _plant_missing(root, tmp_path):
    (root / "kits/seeds/dev.age").unlink()
    return "kits/seeds/dev.age: missing"


def _index_plant(change, expected):
    def plant(root, tmp_path):
        raw = yaml.safe_load((root / seeds.INDEX).read_text(encoding="ascii"))
        change(raw)
        (root / seeds.INDEX).write_text(yaml.safe_dump(raw), encoding="ascii")
        return expected
    return plant


PLANTS = {
    "whole copy": _plant_whole_copy,
    "one line": _plant_one_line,
    "seen kit seed": _plant_seen_kit_seed,
    "inside a line": _plant_inside_a_line,
    "on a command line": _plant_command_line,
    "glued to other characters": _plant_glued,
    "in a run of hexadecimal digits": _plant_hex_run,
    "the set seed of a seen kit": _plant_seen_set_seed,
    "private key": _plant_private_key,
    "stray file": _plant_stray_file,
    "binary": _plant_binary,
    "missing": _plant_missing,
    "format": _index_plant(lambda raw: raw.update(format=2), "format is 2"),
    "unknown key": _index_plant(lambda raw: raw.update(keys=1), "unknown keys keys"),
    "recipient": _index_plant(lambda raw: raw.update(recipient="age1short"),
                              "not an age public key"),
    "no recipient": _index_plant(lambda raw: raw.update(recipient=None),
                                 "seeds without a recipient"),
    "split": _index_plant(lambda raw: raw["seeds"]["dev"].update(split="train"),
                          "split 'train' is not one of"),
    "hash": _index_plant(lambda raw: raw["seeds"]["dev"].update(sha256="abc"),
                         "sha256 is not 64 hexadecimal digits"),
    "name": _index_plant(lambda raw: raw["seeds"].update({"Dev": raw["seeds"]["dev"]}),
                         "a name is lower case"),
    "same seed twice": _index_plant(
        lambda raw: raw["seeds"].update({"dev-2": dict(raw["seeds"]["dev"])}),
        "the same seed and split as 'dev'"),
    "no kits": _index_plant(lambda raw: raw["seeds"]["dev"].pop("kits"),
                            "keys are split, sha256, kits, freeze"),
    "a train kit": _index_plant(lambda raw: raw["seeds"]["dev"].update(kits=[1, 5, 6, 7, 15]),
                                "kit 1 of the set is a train kit, not a dev kit"),
    "four kits": _index_plant(lambda raw: raw["seeds"]["dev"].update(kits=[5, 6, 7, 15]),
                              "an exam takes at least 5 kits"),
    "a freeze of a dev seed": _index_plant(lambda raw: raw["seeds"]["dev"].update(freeze="f-1"),
                                           "a dev seed serves no freeze"),
    "a sealed seed without a freeze": _index_plant(
        lambda raw: raw["seeds"]["dev"].update(split="sealed"),
        "a sealed seed names the one freeze it serves"),
    "a freeze served twice": _index_plant(
        lambda raw: raw["seeds"].update({
            "sealed-1": {"split": "sealed", "sha256": "1" * 64, "kits": [1, 2, 3, 4, 5],
                         "freeze": "f-1"},
            "sealed-2": {"split": "sealed", "sha256": "2" * 64, "kits": [1, 2, 3, 4, 5],
                         "freeze": "f-1"}}),
        "is served by 'sealed-1' already"),
    "one seed as a dev seed and a sealed seed": _index_plant(
        lambda raw: raw["seeds"].update({
            "sealed-1": {"split": "sealed", "sha256": raw["seeds"]["dev"]["sha256"],
                         "kits": [1, 2, 3, 4, 5], "freeze": "f-1"}}),
        "are one seed; a sealed seed is no other seed"),
}


@pytest.mark.parametrize("name", sorted(PLANTS))
def test_each_plant_is_found(tmp_path, name):
    root, _ = _sealed(tmp_path)
    assert seeds.problems(root, _names(root)) == []
    expected = PLANTS[name](root, tmp_path)
    found = seeds.problems(root, _names(root))
    assert any(expected in line for line in found), found


def test_mask_lines_are_written_inside_actions_only(tmp_path):
    assert seeds.mask_lines(SEED, {}) == []
    assert seeds.mask_lines(SEED, {"GITHUB_ACTIONS": "true"}) == [
        "::add-mask::" + SEED.strip()]


def test_the_seeds_folder_is_no_kit_folder_of_real_data(tmp_path):
    root, _ = _sealed(tmp_path)
    names = [name for name in _names(root) if name.startswith("kits/seeds/")]
    assert names and kits_of_data.tracked_data_problems(root, names) == []


def test_no_plaintext_seed_and_no_private_key_is_in_git():
    """Acceptance of issue #57: the committed files hold no seed of the index or of the
    seen list in plaintext, and no private key; kits/seeds/ has its shape."""
    root = repo_root()
    assert seeds.problems(root) == []
    assert seeds.lines(root)[-1] == "seeds: ok"
