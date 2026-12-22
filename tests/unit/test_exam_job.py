"""The exam's job: refusals, counts only, the content check of its log (issue #57;
docs/decisions/ADR-041.md). The kit generator is replaced by a writer of manifests:
what is held here is the job, not the kits (the gate exam-2 writes real ones, runs the
round and writes the records)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from pyrage import x25519

from specfirst.exam import freeze, job, seeds
from specfirst.gen import decisions, splits
from specfirst.gen import kits as genkits
from specfirst.gen.rng import seed_sha256
from specfirst.score import roundcheck

# A seed of the exam: 64 hexadecimal digits on one line (seeds.SEED_FORM).
SEED = "9a8b7c6d5e4f30211203f4e5d6c7b8a9" "0123456789abcdef0123456789abcdef\n"
TAG = "catalog-4-freeze"


KITS = {"dev": [5, 6, 7, 15, 16], "test": [8, 9, 10, 18, 19], "sealed": [1, 2, 3, 4, 5]}


def _root(tmp_path: Path, split: str = "dev") -> tuple[Path, dict[str, str]]:
    root = tmp_path / "checkout"
    (root / "kits/seeds").mkdir(parents=True)
    identity = x25519.Identity.generate()
    seeds.write(root, {"recipient": str(identity.to_public()), "seeds": {}})
    plain = tmp_path / "outside" / "seed.txt"
    plain.parent.mkdir()
    plain.write_text(SEED, encoding="ascii")
    seeds.encrypt(root, "exam-a", split, str(plain), KITS[split],
                  TAG if split == "sealed" else None)
    return root, {seeds.KEY_VARIABLE: str(identity)}


def _by_hand(root: Path, **changes) -> None:
    """The index of the seed exam-a written by hand, around the checks of `encrypt`."""
    index = seeds.load(root)
    index["seeds"]["exam-a"].update(changes)
    seeds.write(root, index)


@pytest.fixture(autouse=True)
def _fake_generator(monkeypatch):
    def generate(root, seed, out, split="train", with_r=True, say=None, number=None, tier=None):
        out.mkdir(parents=True)
        manifest = {"id": f"pgx{seed_sha256(seed)[:6]}", "split": split,
                    "study": {"id": f"PGX{seed_sha256(seed)[:6].upper()}"},
                    "seed_sha256": seed_sha256(seed)}
        genkits.write_manifest(out, manifest)
        return manifest
    monkeypatch.setattr(genkits, "generate", generate)
    # The kits here are manifests alone: #47's check gets what it reads of them by hand.
    monkeypatch.setattr(job, "content_of", lambda root, folders: roundcheck.Secrets())
    # The checkouts here hold no standard: a sealed exam runs on the code of its freeze
    # (tests/unit/test_exam_freeze.py holds that check on a real tree).
    monkeypatch.setattr(freeze, "kits_problems", lambda root, repo, tag: [])
    monkeypatch.setattr(freeze, "record_problems", lambda root, records, repo, tag: [])


def _kits(root, environ, tmp_path, freeze=None, round_text="1", allow_test_only=True):
    """The kits of the seed exam-a. Its sealed exams are throwaway seeds, as the gate
    exam-2's: `allow_test_only` lets them be written while the held-out family is the
    test-only stand-in (ADR-041, the amendment of 2026-12-13); the tests of that refusal
    pass False."""
    printed: list[str] = []
    code = job.write_kits(root, "exam-a", tmp_path / "kits", freeze, printed.append,
                          environ, round_text=round_text, allow_test_only=allow_test_only)
    return code, printed


def test_dev_kits_are_written_and_the_log_is_counts(tmp_path):
    root, environ = _root(tmp_path)
    code, printed = _kits(root, environ, tmp_path)
    assert code == 0, printed
    assert printed == ["exam: seed exam-a (dev), 5 kits, round 1",
                       "exam: 5 kits written (dev)", "exam: ok"]
    assert sorted(path.name for path in (tmp_path / "kits").iterdir()) == [
        "kit-005", "kit-006", "kit-007", "kit-015", "kit-016"]
    secrets = job.secrets_of(root, "exam-a", tmp_path / "kits", environ)
    assert len(secrets["a kit's seed"]) == 5 and len(secrets["a kit ID"]) == 10
    assert job.log_problems("\n".join(printed), secrets) == []


def test_a_train_kit_and_a_seen_kit_are_refused_before_any_kit_is_written(tmp_path):
    root, environ = _root(tmp_path)
    splits.write(root, [{"kit": seed_sha256(genkits.kit_seed(SEED, 6)), "split": "dev",
                         "unit": "tfl-ae-summary", "by": "person", "read": "records",
                         "date": "2026-12-08"}])
    _by_hand(root, kits=[2, 6, 7, 15, 16])
    code, printed = _kits(root, environ, tmp_path)
    assert code == 1
    assert "exam: refused: kit 2 of the set is a train kit, not a dev kit" in printed
    assert "exam: refused: kit 6 of the set is on the seen list" in printed
    assert printed[-1] == "exam: FAILED"
    assert not (tmp_path / "kits").exists()


def _record(root: Path, unit: str, number: int, split: str, freeze: str | None) -> None:
    path = root / job.ROUNDS / unit / f"round-{number:03d}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"conditions": {"split": split, "freeze": freeze}}),
                    encoding="ascii")


def test_a_sealed_exam_runs_only_on_the_code_of_its_freeze(tmp_path, monkeypatch):
    """Review N9 and P10-F1 of exam-2 (ADR-041, the amendment of 2026-12-11): the wait of
    sealed exams is lifted, and a sealed seed whose code is not that of its freeze tag's
    commit is refused before any kit is written."""
    assert not hasattr(job, "SEALED_WAITS") and not hasattr(job, "WAITS")
    differs = f"exam: refused: src/ differs from the freeze {TAG}"
    asked = []
    monkeypatch.setattr(freeze, "kits_problems",
                        lambda root, repo, tag: asked.append((root, repo, tag)) or [differs])
    root, environ = _root(tmp_path, "sealed")
    code, printed = _kits(root, environ, tmp_path, TAG, "5")
    assert code == 1 and differs in printed and printed[-1] == "exam: FAILED", printed
    assert asked == [(root, root, TAG)]  # the job's checkout holds the tag
    assert not (tmp_path / "kits").exists()
    assert job.log_problems("\n".join(printed), {"a line of the seed": [SEED.strip()]}) == []
    monkeypatch.setattr(freeze, "kits_problems", lambda root, repo, tag: [])
    code, printed = _kits(root, environ, tmp_path, TAG, "5")
    assert code == 0 and printed[-3:] == [f"exam: the code is that of the freeze {TAG}",
                                          "exam: 5 kits written (sealed)", "exam: ok"], printed
    # Review P11-N5: when the check itself fails (git), the exam does not run.
    def fails(root, repo, tag):
        raise freeze.FreezeError("git archive failed")
    monkeypatch.setattr(freeze, "kits_problems", fails)
    shutil.rmtree(tmp_path / "kits")
    code, printed = _kits(root, environ, tmp_path, TAG, "5")
    assert code == 1 and printed[-1] == "exam: FAILED (FreezeError)", printed
    assert not (tmp_path / "kits").exists()
    root, environ = _root(tmp_path / "dev")
    monkeypatch.setattr(freeze, "kits_problems", lambda root, repo, tag: [differs])
    assert _kits(root, environ, tmp_path / "dev")[0] == 0  # no freeze, no check


TEST_ONLY = "exam: refused: the sealed kits would be written in the test-only family h0-test"


def test_a_sealed_seed_is_refused_while_its_kits_would_be_test_only(tmp_path, monkeypatch):
    """ADR-041, the amendment of 2026-12-13 (ADR-049, decision 4): a sealed kit draws every
    paragraph from the held-out family, now the test-only stand-in h0-test, so a sealed seed
    is refused before any kit is written. The gate's keyword lets a throwaway seed through;
    the real family lifts the refusal with no change of the job; a dev seed never meets it."""
    root, environ = _root(tmp_path, "sealed")
    code, printed = _kits(root, environ, tmp_path, TAG, "5", allow_test_only=False)
    assert code == 1 and TEST_ONLY in printed and printed[-1] == "exam: FAILED", printed
    assert not (tmp_path / "kits").exists()
    assert job.log_problems("\n".join(printed), {"a line of the seed": [SEED.strip()]}) == []
    code, printed = _kits(root, environ, tmp_path, TAG, "5", allow_test_only=True)
    assert code == 0 and TEST_ONLY not in printed, printed
    dev, dev_environ = _root(tmp_path / "dev")
    assert _kits(dev, dev_environ, tmp_path / "dev", allow_test_only=False)[0] == 0
    shutil.rmtree(tmp_path / "kits")
    monkeypatch.setitem(decisions.HELD_OUT, "phrasing", "m1")  # a family not test-only
    code, printed = _kits(root, environ, tmp_path, TAG, "5", allow_test_only=False)
    assert code == 0 and TEST_ONLY not in printed, printed


def test_a_kit_whose_manifest_says_test_only_is_refused_and_the_kits_removed(
        tmp_path, monkeypatch):
    """ADR-041, the amendment of 2026-12-13: after each kit is written its manifest is read;
    a kit of any split that says `documents.test_only` is refused, and the kits written are
    removed from the folder of the kits, so no round reads them."""
    fake = genkits.generate

    def generate(root, seed, out, split="train", with_r=True, say=None, number=None,
                 tier=None):
        manifest = fake(root, seed, out, split, with_r, say, number, tier)
        if number == 7:  # the third kit of the set
            manifest["documents"] = {"test_only": ["h0-test"]}
            genkits.write_manifest(out, manifest)
        return manifest
    monkeypatch.setattr(genkits, "generate", generate)
    root, environ = _root(tmp_path)
    line = "exam: refused: kit 7 of the set is of the test-only family h0-test"
    code, printed = _kits(root, environ, tmp_path, allow_test_only=False)
    assert code == 1 and line in printed and printed[-1] == "exam: FAILED", printed
    assert not (tmp_path / "kits").exists()
    assert job.log_problems("\n".join(printed), {"a line of the seed": [SEED.strip()]}) == []
    given = tmp_path / "given"  # an empty folder the job was given stays, empty
    given.mkdir()
    printed = []
    code = job.write_kits(root, "exam-a", given, None, printed.append, environ,
                          allow_test_only=False)
    assert code == 1 and line in printed and given.is_dir() and not any(given.iterdir())
    code, printed = _kits(root, environ, tmp_path, allow_test_only=True)
    assert code == 0, printed


def test_the_marks_of_a_kit_and_those_a_sealed_kit_has_now(tmp_path, monkeypatch):
    """The predicate the job's check after each kit and the gate exam-2's kits steps share
    (ADR-041, the amendment of 2026-12-13): the test-only families a manifest names, and
    those a sealed kit names while the held-out family is the stand-in, none after."""
    from specfirst.exam import sealgate

    for documents, marks in (({"test_only": ["h0-test"]}, ["h0-test"]), ({}, []),
                             (None, []), ({"test_only": True}, [True])):
        folder = tmp_path / f"kit-{len(list(tmp_path.iterdir())):03d}"
        folder.mkdir()
        genkits.write_manifest(folder, {"id": "k", **({"documents": documents}
                                                      if documents is not None else {})})
        assert job.test_only_marks(folder) == marks, documents
    assert sealgate._sealed_marks() == ["h0-test"]
    monkeypatch.setitem(decisions.HELD_OUT, "phrasing", "m1")
    assert sealgate._sealed_marks() == []


def test_one_seed_under_a_sealed_name_and_another_is_refused(tmp_path):
    """Review F4 of exam-2: the kits of a seed do not depend on its split."""
    root, environ = _root(tmp_path, "sealed")
    index = seeds.load(root)
    index["seeds"]["exam-b"] = {**index["seeds"]["exam-a"], "split": "dev",
                                "kits": KITS["dev"], "freeze": None}
    seeds.write(root, index)
    (root / "kits/seeds/exam-b.age").write_bytes((root / "kits/seeds/exam-a.age").read_bytes())
    for name, tag in (("exam-a", TAG), ("exam-b", None)):
        printed: list[str] = []
        code = job.write_kits(root, name, tmp_path / name, tag, printed.append, environ,
                              allow_test_only=True)  # this refusal alone
        other = "exam-b" if name == "exam-a" else "exam-a"
        assert code == 1, printed
        assert f"exam: refused: the seed {name} is also the seed {other} of the index" in printed
        assert not (tmp_path / name).exists()


def test_a_second_sealed_exam_of_a_freeze_is_refused(tmp_path, monkeypatch):
    """Acceptance of issue #57: a second sealed run for one freeze is refused."""
    root, environ = _root(tmp_path, "sealed")
    _record(root, "tfl-ae-summary", 3, "dev", None)
    _record(root, "tfl-ae-summary", 4, "sealed", "catalog-3-freeze")
    code, printed = _kits(root, environ, tmp_path, TAG, "5")
    assert code == 0 and printed[-2] == "exam: 5 kits written (sealed)", printed
    assert {genkits.read_manifest(path)["split"] for path in (tmp_path / "kits").iterdir()} == {
        "sealed"}
    _record(root, "tfl-ae-summary", 5, "sealed", TAG)
    code, printed = _kits(root, environ, tmp_path / "again", TAG, "6")
    assert code == 1
    assert f"exam: refused: a sealed round of the freeze {TAG} exists (1 record)" in printed
    assert not (tmp_path / "again" / "kits").exists()


def test_a_sealed_seed_serves_its_one_freeze(tmp_path):
    """Review N5 of read-1e: a sealed seed's kits run once, for the freeze it names."""
    root, environ = _root(tmp_path, "sealed")
    code, printed = _kits(root, environ, tmp_path, "catalog-5-freeze")
    assert code == 1 and "exam: refused: the seed exam-a serves another freeze" in printed
    assert not (tmp_path / "kits").exists()


def test_a_round_number_already_recorded_is_refused(tmp_path):
    """A record is written once (ADR-039), and every unit of an exam takes its number."""
    root, environ = _root(tmp_path)
    _record(root, "mod-treatment", 2, "dev", None)
    code, printed = _kits(root, environ, tmp_path, round_text="2")
    assert code == 1 and "exam: refused: round 2 is recorded already (1 unit)" in printed
    assert not (tmp_path / "kits").exists()


@pytest.mark.parametrize("split, freeze, kits, round_text, expected", [
    ("sealed", None, None, "1", "exam: refused: a sealed seed needs a freeze tag"),
    ("dev", TAG, None, "1", "exam: refused: a freeze tag is for a sealed seed only"),
    ("dev", None, [5, 6, 7, 15], "1", "exam: refused: an exam takes at least 5 kits"),
    ("dev", None, [5, 5, 6, 7, 15], "1", "exam: refused: the kits are 1 to 50, each once"),
    ("dev", None, [0, 5, 6, 7, 15], "1", "exam: refused: the kits are 1 to 50, each once"),
    ("dev", None, "five", "1", "exam: refused: the kits are 1 to 50, each once"),
    ("dev", "bad tag!", None, "1", "exam: FAILED (FreezeTag)"),
    ("dev", "catalog@4", None, "1", "exam: FAILED (FreezeTag)"),
    ("dev", "Catalog-4", None, "1", "exam: FAILED (FreezeTag)"),
    ("dev", None, None, "0", "exam: refused: a round is a number from 1 to 999"),
    ("dev", None, None, "1000", "exam: refused: a round is a number from 1 to 999"),
    ("dev", None, None, "x", "exam: refused: a round is a number from 1 to 999"),
])
def test_each_refusal_has_its_line(tmp_path, split, freeze, kits, round_text, expected):
    """The kits of the index are held to their rules again, in case it was written by
    hand (`_by_hand`); `exam check` and `encrypt` refuse such an index first."""
    root, environ = _root(tmp_path, split)
    if kits is not None:
        _by_hand(root, kits=kits)
    code, printed = _kits(root, environ, tmp_path, freeze, round_text)
    assert code == 1 and expected in printed, printed
    assert job.log_problems("\n".join(printed), {"a line of the seed": [SEED.strip()]}) == []


def test_before_the_owners_steps_the_job_is_reported_not_failed(tmp_path):
    """No secret, no key pair, no seed: the job says which step is missing, writes no kit
    and ends well; under Actions each line is also a notice."""
    root, _ = _root(tmp_path)
    code, printed = _kits(root, {}, tmp_path)
    assert code == 0 and printed == [job.NOT_RUN_KEY], printed
    assert not (tmp_path / "kits").exists()
    empty = tmp_path / "empty"
    (empty / "kits/seeds").mkdir(parents=True)
    seeds.write(empty, {"recipient": None, "seeds": {}})
    printed = []
    assert job.write_kits(empty, "exam-a", tmp_path / "kits", None,
                          printed.append, {"GITHUB_ACTIONS": "true"}) == 0
    assert printed == [job.NOTICE + job.NOT_RUN_SEEDS[len("exam: "):], job.NOT_RUN_SEEDS,
                       job.NOTICE + job.NOT_RUN_KEY[len("exam: "):], job.NOT_RUN_KEY]
    assert job.log_problems("\n".join(printed), job.secrets_of(empty, "exam-a", None, {})) == []
    for step in (job.run_round, ):
        printed = []
        assert step(root, "1", tmp_path / "kits", tmp_path / "work", 5.0, printed.append) == 0
        assert printed == ["exam: round: no kits, not run"]
    printed = []
    assert job.record_round(root, "1", tmp_path / "kits", tmp_path / "work",
                            tmp_path / "rounds", None, printed.append) == 0
    assert printed == ["exam: record: no kits, not run"]


def test_a_wrong_key_or_an_unknown_seed_fails(tmp_path):
    root, _ = _root(tmp_path)
    wrong = {seeds.KEY_VARIABLE: str(x25519.Identity.generate())}
    code, printed = _kits(root, wrong, tmp_path)
    assert code == 1
    assert printed[0].startswith("exam: the key does not open the seed exam-a")
    printed = []
    assert job.write_kits(root, "exam-b", tmp_path / "kits", None,
                          printed.append, wrong) == 1
    assert printed[0] == "exam: the seed exam-b is not in kits/seeds/seeds.yaml"


def test_the_kits_go_to_an_empty_folder_outside_every_checkout(tmp_path):
    root, environ = _root(tmp_path)
    (root / ".git").mkdir()
    printed: list[str] = []
    assert job.write_kits(root, "exam-a", root / "kits-here", None,
                          printed.append, environ) == 1
    assert "exam: refused: the folder of the kits lies outside every checkout and is " \
           "empty" in printed


def test_the_mask_commands_go_to_their_own_channel(tmp_path):
    """Review F8 of exam-2: a mask command holds a line of the seed; it goes past the log
    file (`--mask-fd`), and in the log it is refused."""
    root, environ = _root(tmp_path)
    environ = {**environ, "GITHUB_ACTIONS": "true"}
    printed: list[str] = []
    masks: list[str] = []
    assert job.write_kits(root, "exam-a", tmp_path / "kits", None, printed.append, environ,
                          mask=masks.append) == 0
    assert masks == [job.MASK + SEED.strip()]
    assert not any(job.MASK in line for line in printed)
    secrets = job.secrets_of(root, "exam-a", tmp_path / "kits", environ)
    assert job.log_problems("\n".join(printed), secrets) == []
    printed = []
    assert job.write_kits(root, "exam-a", tmp_path / "kits-2", None, printed.append,
                          environ) == 0
    found = job.log_problems("\n".join(printed), secrets)
    assert found == ["exam: log: line 1 holds a line of the seed"], found


def test_exam_kits_writes_the_mask_commands_to_the_descriptor_it_is_given(
        tmp_path, monkeypatch, capsys):
    """`exam kits --mask-fd 3` in the workflow, after `exec 3>&1`: the mask commands go
    to the descriptor, and stdout, which the step tees into exam.log, has none."""
    import os

    from specfirst.exam import command

    root, environ = _root(tmp_path)
    monkeypatch.setenv(seeds.KEY_VARIABLE, environ[seeds.KEY_VARIABLE])
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    read, write = os.pipe()
    try:
        code = command.main(root, ["kits", "exam-a", "--round", "1", "--out",
                                   str(tmp_path / "kits"), "--mask-fd", str(write)])
        os.close(write)
        masks = os.read(read, 65536).decode("ascii")
    finally:
        os.close(read)
    out = capsys.readouterr().out
    assert code == 0, out
    assert masks == job.MASK + SEED.strip() + "\n"
    assert job.MASK not in out and SEED.strip() not in out
    assert out.splitlines()[-1] == "exam: ok"


def test_a_line_with_a_secret_is_withheld_and_fails(tmp_path):
    printed: list[str] = []
    say = job.say_checked(printed.append, lambda: ["pgx123abc"])
    assert say("exam: ok") is True
    assert say("exam: seed pgx123abc (dev), 1 kits, round 1") is False
    assert say("kit pgx999 written") is False
    content = roundcheck.Secrets(decision_ids={"pop.safety.rule"})
    say = job.say_checked(printed.append, lambda: [], lambda: content)
    assert say("exam: sealed for the freeze pop.safety.rule") is False
    assert printed == ["exam: ok", job.WITHHELD, job.WITHHELD, job.WITHHELD]


def test_the_round_prints_counts_and_keeps_the_harness_output_in_its_folder(
        tmp_path, monkeypatch):
    from specfirst.harness import ledger

    root, environ = _root(tmp_path)
    assert _kits(root, environ, tmp_path)[0] == 0
    kit_id = genkits.read_manifest(tmp_path / "kits/kit-005")["id"]
    names = []

    def run_round(root, kit_dirs, tasks_dir, runs_dir, cache, name, mode, cap, policy,
                  transport=None):
        names.append(name)
        print(f"run {kit_id}-r0: live")  # what the harness prints names the kit
        return {"scored": 2, "failed": 1, "not_started": [], "usd": 0.5}, []
    monkeypatch.setattr(ledger, "run_round", run_round)
    printed: list[str] = []
    code = job.run_round(root, "7", tmp_path / "kits", tmp_path / "work", 5.0, printed.append)
    assert code == 1 and names == ["exam-007"]
    assert printed == ["exam: round: 5 runs, 2 scored, 1 failed, 0 not started; USD 0.50 "
                       "of a cap of USD 5.00", "exam: FAILED"]
    assert kit_id in (tmp_path / "work/round.out").read_text(encoding="utf-8")
    secrets = job.secrets_of(root, "exam-a", tmp_path / "kits", environ)
    assert job.log_problems("\n".join(printed), secrets) == []


def test_the_record_step_writes_one_record_per_unit_and_prints_counts(tmp_path, monkeypatch):
    from specfirst.score import rounds

    root, environ = _root(tmp_path)
    assert _kits(root, environ, tmp_path)[0] == 0
    runs = tmp_path / "work" / "runs" / "exam-001"
    for unit in ("mod-treatment", "tfl-ae-summary"):
        (runs / unit).mkdir(parents=True)
    found = [rounds.Run(runs / "one", {"task": {"units": ["tfl-ae-summary", "mod-treatment"]}},
                        True)]
    monkeypatch.setattr(rounds, "find_runs", lambda folders: found)
    asked: list[str] = []

    # read-1e's make takes `kit_sets` (ADR-046, decision 8): a stand-in without it hid
    # that the step named none (review P3-F1 of read-1e); this one requires it.
    def make(root, unit, number, folders, kits_dir=None, freeze=None, *, kit_sets,
             allow_test_only):
        asked.append(kit_sets)
        assert allow_test_only is False  # only the gate exam-2 passes it
        record = {"unit": unit, "round": number, "kits": {"count": 5}, "lines": [],
                  "left_out": {"kit_missing": 0, "kit_differs": 0, "set_unknown": 5,
                               "not_current": 0, "failed": {}, "kits_without_run": 0}}
        return rounds.Made(record, [])
    written = []

    def write(root, made, out):
        path = rounds.path_of(out, made.record["unit"], made.record["round"])
        path.parent.mkdir(parents=True)
        path.write_text("{}", encoding="ascii")
        written.append(path)
        return path
    monkeypatch.setattr(rounds, "make", make)
    monkeypatch.setattr(rounds, "write", write)
    monkeypatch.setattr(rounds, "content_problems", lambda record: [])
    printed: list[str] = []
    out = tmp_path / "rounds"
    assert job.record_round(root, "1", tmp_path / "kits", tmp_path / "work", out, None,
                            printed.append) == 0, printed
    assert asked == ["seeds", "seeds"]  # the kit sets of the exam's rounds: by its seeds
    assert printed == [
        "exam: record: mod-treatment, round 1: 5 kits, 0 lines, 5 runs left out; the content "
        "check passed",
        "exam: record: tfl-ae-summary, round 1: 5 kits, 0 lines, 5 runs left out; the content "
        "check passed", "exam: ok"]
    assert sorted(path.relative_to(out).as_posix() for path in written) == [
        "mod-treatment/round-001.json", "tfl-ae-summary/round-001.json"]
    # A record the check of a committed record refuses never stays to be uploaded.
    monkeypatch.setattr(rounds, "content_problems", lambda record: ["a planted problem"])
    printed = []
    assert job.record_round(root, "1", tmp_path / "kits", tmp_path / "work",
                            tmp_path / "rounds-2", None, printed.append) == 1
    assert printed == ["exam: FAILED (ContentCheck)"]
    assert not any((tmp_path / "rounds-2").rglob("*.json"))
    monkeypatch.setattr(rounds, "content_problems", lambda record: [])
    # Review F2 and N1 of exam-2: a sealed record that scores no line is not kept, nor a
    # line that holds some of the kits and not all.
    for number, (lines, tag, expected) in enumerate((
            ([], TAG, [job.NO_LINE, "exam: FAILED"]),
            ([{"kits": 3}], None, ["exam: FAILED (PartialLine)"]),
            ([{"kits": 5}], TAG, None),
            ([{"kits": 5}], TAG, [f"exam: refused: src/ differs from the freeze {TAG}",
                                  "exam: FAILED"]),
            ([{"kits": 5}], TAG, ["exam: FAILED (FreezeError)"]))):
        def make(root, unit, number, folders, kits_dir=None, freeze=None, *, kit_sets,
                 allow_test_only, lines=lines):
            assert kit_sets == "seeds" and allow_test_only is False
            record = {"unit": unit, "round": number, "kits": {"count": 5}, "lines": lines,
                      "left_out": {"kit_missing": 0, "kit_differs": 0, "set_unknown": 0,
                                   "not_current": 0, "failed": {}, "kits_without_run": 0}}
            return rounds.Made(record, [])
        monkeypatch.setattr(rounds, "make", make)
        # Review N9 of exam-2: the records of a sealed round are held to its freeze; when
        # the check itself fails (git), no record is kept (review P11-N5).
        def held(root, records, repo, tag, n=number):
            if n == 4:
                raise freeze.FreezeError("git archive failed")
            return [f"exam: refused: src/ differs from the freeze {tag}"] if n == 3 else []
        monkeypatch.setattr(freeze, "record_problems", held)
        printed = []
        folder = tmp_path / f"rounds-{number + 3}"
        code = job.record_round(root, "1", tmp_path / "kits", tmp_path / "work", folder,
                                tag, printed.append)
        if expected is None:
            assert code == 0 and printed[-1] == "exam: ok", printed
        else:
            assert code == 1 and printed == expected, printed
            assert not any(folder.rglob("*.json"))
    assert all(job.allowed(line) for line in (job.NO_LINE, "exam: FAILED (PartialLine)"))


def test_an_error_reading_the_kits_prints_its_class_only(tmp_path, monkeypatch):
    """Review N3 of exam-2: what an error says may name a kit."""
    root, environ = _root(tmp_path)
    assert _kits(root, environ, tmp_path)[0] == 0

    def content_of(root, folders):
        raise ValueError("kit pgx123abc: a message that names a kit")
    monkeypatch.setattr(job, "content_of", content_of)
    for step in (lambda printed: job.run_round(root, "1", tmp_path / "kits",
                                               tmp_path / "work", 5.0, printed.append),
                 lambda printed: job.record_round(root, "1", tmp_path / "kits",
                                                  tmp_path / "work", tmp_path / "rounds",
                                                  None, printed.append)):
        printed: list[str] = []
        assert step(printed) == 1
        assert printed == ["exam: FAILED (ValueError)"], printed


def test_the_log_check_finds_each_planted_line(tmp_path):
    root, environ = _root(tmp_path)
    _kits(root, environ, tmp_path)
    secrets = job.secrets_of(root, "exam-a", tmp_path / "kits", environ)
    manifest = genkits.read_manifest(tmp_path / "kits/kit-006")
    content = roundcheck.Secrets(kit_ids={"sfqmzk2x"}, decision_ids={"pop.safety.rule"},
                                 values={"alphabetical"})
    good = "2026-12-08T10:00:00.1234567Z exam: ok"
    plants = {
        "a line of the seed": f"exam: ok {SEED.strip()}",
        "a kit's seed": "x " + genkits.kit_seed(SEED, 7).replace("\n", ""),
        "a kit ID": f"exam: refused: {manifest['study']['id']}",
        "the SHA-256 of a kit.yaml": f"sha {manifest['seed_sha256']}",
        "not a line of the exam's own": "exam: 3 kits written (dev), the first is kit-005",
        "#47: a kit ID": "exam: the seed sfqmzk2x is not in kits/seeds/seeds.yaml",
        "#47: a decision ID": "exam: sealed for the freeze pop.safety.rule",
        "#47: a value": "exam: the seed alphabetical is not in kits/seeds/seeds.yaml",
        "#47: a SHA-256": "exam: sealed for the freeze " + "ab" * 32,
        "#47: the form of a kit ID": "exam: sealed for the freeze sfzzzzzz",
        "a mask of another string": job.MASK + "not-the-seed",
        "a mask command of the seed": job.MASK + SEED.strip(),
    }
    assert job.log_problems(good, secrets, content) == []
    for kind, line in plants.items():
        found = job.log_problems(good + "\n" + line, secrets, content)
        assert len(found) == 1, (kind, found)
        assert found[0].startswith("exam: log: line 2 ")
        assert job.allowed(found[0]), found[0]
        assert all(item not in found[0] for items in secrets.values() for item in items)
        assert not any(word in found[0] for word in ("sfqmzk2x", "pop.safety", "alphabetical"))
    assert job.log_lines(good, secrets, content)[-1] == "exam: ok"
