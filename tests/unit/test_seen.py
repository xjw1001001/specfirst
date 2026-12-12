"""The seen list of held-out kits (issue #37, item 4; docs/decisions/ADR-041.md).

A dev or test kit whose failure a person or the improver read is marked seen for
that unit: in the repository by its split and seed_sha256 only, its number and ID
beside its seed file, outside every checkout.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from specfirst.gen import kits, splits
from specfirst.gen.rng import seed_sha256
from specfirst.paths import repo_root

SEED = "0f1e2d3c4b5a69788796a5b4c3d2e1f0-a-dev-seed-of-a-test\n"  # 32 characters and more


def _root(tmp_path: Path) -> Path:
    root = tmp_path / "checkout"
    (root / "standard/catalog@1").mkdir(parents=True)
    (root / "standard/catalog@1/catalog.yaml").write_text(
        "units:\n  tfl-ae-soc-pt: {}\n  mod-populations: {}\n", encoding="ascii")
    (root / "kits").mkdir()
    (root / "kits/seen.yaml").write_text("format: 1\nseen: []\n", encoding="ascii")
    return root


def _kit(tmp_path: Path, number: int, split: str | None = None) -> Path:
    folder = tmp_path / "kits-outside" / f"kit-{number:03d}"
    folder.mkdir(parents=True)
    kits.write_manifest(folder, {"id": f"pgx{number:03d}",
                                 "split": split or kits.split_of(number),
                                 "seed_sha256": seed_sha256(kits.kit_seed(SEED, number))})
    return folder


def _seed_file(tmp_path: Path) -> Path:
    path = tmp_path / "seeds" / "dev.seed"
    path.parent.mkdir()
    path.write_text(SEED, encoding="ascii")
    return path


def test_a_dev_kit_is_marked_seen_by_hash_and_its_reference_stays_by_the_seed(tmp_path):
    root, seed = _root(tmp_path), _seed_file(tmp_path)
    kit = _kit(tmp_path, 6)
    row = splits.add(root, kit, "tfl-ae-soc-pt", "person", "transcript", "2026-12-08", seed)
    assert row["split"] == "dev" and row["kit"] == seed_sha256(kits.kit_seed(SEED, 6))
    committed = (root / splits.SEEN).read_text(encoding="ascii")
    assert "pgx006" not in committed and SEED.strip() not in committed
    refs = yaml.safe_load(splits.refs_path(seed).read_text(encoding="ascii"))
    assert refs["kits"][row["kit"]] == {"number": 6, "id": "pgx006", "split": "dev"}
    assert splits.problems(root) == []
    assert splits.seen_units(root, row["kit"]) == ("tfl-ae-soc-pt",)
    assert splits.seen_count(splits.load(root), "tfl-ae-soc-pt",
                             [row["kit"], "f" * 64]) == (1, 2)
    assert splits.seen_count(splits.load(root), "mod-populations", [row["kit"]]) == (0, 1)
    # A second unit of the same kit, and a test kit with its number given.
    splits.add(root, kit, "mod-populations", "improver", "failures", "2026-12-09", seed)
    splits.add(root, _kit(tmp_path, 9), "tfl-ae-soc-pt", "person", "records", "2026-12-09",
               seed, number=9)
    assert splits.problems(root) == []
    assert len(splits.load(root)) == 3
    assert splits.lines(root)[-1] == "seen list: ok"


@pytest.mark.parametrize(("number", "split", "why"), [
    (1, None, "only a dev or test kit"),
    (2, "sealed", "only a dev or test kit"),
])
def test_a_train_or_sealed_kit_is_not_marked_seen(tmp_path, number, split, why):
    root, seed = _root(tmp_path), _seed_file(tmp_path)
    with pytest.raises(splits.SeenError, match=why):
        splits.add(root, _kit(tmp_path, number, split), "tfl-ae-soc-pt", "person",
                   "transcript", "2026-12-08", seed)


def test_what_add_refuses(tmp_path):
    root, seed = _root(tmp_path), _seed_file(tmp_path)
    kit = _kit(tmp_path, 5)
    other = tmp_path / "other.seed"
    other.write_text("another seed of a test, of more than 32 characters\n", encoding="ascii")
    short = tmp_path / "short.seed"
    short.write_text("a short seed\n", encoding="ascii")
    with pytest.raises(splits.SeenError, match="at least 128 bits of randomness"):
        splits.add(root, kit, "tfl-ae-soc-pt", "person", "transcript", "2026-12-08", short)
    with pytest.raises(splits.SeenError, match="not the seed of this kit"):
        splits.add(root, kit, "tfl-ae-soc-pt", "person", "transcript", "2026-12-08", other)
    with pytest.raises(splits.SeenError, match="no unit of the catalog"):
        splits.add(root, kit, "tfl-nothing", "person", "transcript", "2026-12-08", seed)
    with pytest.raises(splits.SeenError, match="YYYY-MM-DD"):
        splits.add(root, kit, "tfl-ae-soc-pt", "person", "transcript", "8 Dec", seed)
    with pytest.raises(splits.SeenError, match="`by` is one of"):
        splits.add(root, kit, "tfl-ae-soc-pt", "someone", "transcript", "2026-12-08", seed)
    splits.add(root, kit, "tfl-ae-soc-pt", "person", "transcript", "2026-12-08", seed)
    with pytest.raises(splits.SeenError, match="already seen"):
        splits.add(root, kit, "tfl-ae-soc-pt", "person", "records", "2026-12-09", seed)


def test_no_row_is_written_when_the_reference_cannot_be(tmp_path):
    root = _root(tmp_path)
    kit, seed = _kit(tmp_path, 6), _seed_file(tmp_path)
    splits.refs_path(seed).mkdir()  # the reference's path is taken: it cannot be written
    with pytest.raises(OSError):
        splits.add(root, kit, "tfl-ae-soc-pt", "person", "transcript", "2026-12-08", seed)
    assert splits.load(root) == []
    splits.refs_path(seed).rmdir()
    splits.add(root, kit, "tfl-ae-soc-pt", "person", "transcript", "2026-12-08", seed)
    assert len(splits.load(root)) == 1


def test_a_seed_file_inside_a_checkout_is_refused(tmp_path):
    from specfirst.gen.command import SeedError

    root = _root(tmp_path)
    (root / ".git").write_text("gitdir: elsewhere\n", encoding="ascii")
    inside = root / "dev.seed"
    inside.write_text(SEED, encoding="ascii")
    with pytest.raises(SeedError, match="inside the checkout"):
        splits.add(root, _kit(tmp_path, 6), "tfl-ae-soc-pt", "person", "transcript",
                   "2026-12-08", inside)


@pytest.mark.parametrize(("row", "why"), [
    ({"kit": "abc"}, "not 64 hexadecimal digits"),
    ({"split": "train"}, "is not dev or test"),
    ({"unit": "tfl-nothing"}, "no unit of the catalog"),
    ({"by": "anyone"}, "`by` is"),
    ({"read": "everything"}, "`read` is"),
    ({"date": "yesterday"}, "is not YYYY-MM-DD"),
    ({"note": "a kit ID"}, "the keys are"),
], ids=["kit", "split", "unit", "by", "read", "date", "extra-key"])
def test_the_seen_list_is_held_to_its_format(tmp_path, row, why):
    root = _root(tmp_path)
    good = {"kit": "b" * 64, "split": "dev", "unit": "tfl-ae-soc-pt", "by": "person",
            "read": "transcript", "date": "2026-12-08"}
    (root / splits.SEEN).write_text(yaml.safe_dump({"format": 1, "seen": [{**good, **row}]},
                                                   sort_keys=False), encoding="ascii")
    assert any(why in problem for problem in splits.problems(root)), splits.problems(root)


def test_unsorted_twice_and_two_splits_are_refused(tmp_path):
    root = _root(tmp_path)
    row = {"kit": "b" * 64, "split": "dev", "unit": "tfl-ae-soc-pt", "by": "person",
           "read": "transcript", "date": "2026-12-08"}
    for rows, why in (([{**row, "kit": "c" * 64}, row], "not sorted"),
                      ([row, row], "more than one row"),
                      ([row, {**row, "unit": "mod-populations", "split": "test"}],
                       "two splits")):
        (root / splits.SEEN).write_text(yaml.safe_dump({"format": 1, "seen": rows},
                                                       sort_keys=False), encoding="ascii")
        assert any(why in problem for problem in splits.problems(root)), why


def test_the_committed_seen_list_is_in_its_format():
    assert splits.problems(repo_root()) == []
