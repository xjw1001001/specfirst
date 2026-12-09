"""Seed files encrypted to the key of the exam (issue #57; docs/decisions/ADR-041.md).

Every key here is a throwaway key made by the test: the key of the exam is the
owner's, and no test or gate sees it.
"""

from __future__ import annotations

import stat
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

SEED = "9a8b7c6d5e4f30211203f4e5d6c7b8a9-an-exam-seed-of-a-test\n"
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
