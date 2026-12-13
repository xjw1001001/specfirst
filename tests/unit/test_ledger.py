"""The cost ledger of a round and the shape of the reader's workflow
(specfirst.harness.ledger and .workflow; issue #53; docs/decisions/ADR-037.md).

The run records here are written by hand, in the shape of an API run's run.json
(record version 2; ADR-038): the ledger is a function of them. Every check is held
against a planted defect (rule R5).
"""

from __future__ import annotations

import copy

import pytest

from specfirst.harness import ledger, record, workflow


def made(run: str, provenance: str = "fresh", failure: str | None = None, usd: float = 0.78,
         live: int = 1, retries: int = 0) -> dict:
    """The record of a run, as the ledger reads it."""
    answered = failure is None or failure in ("refusal", "max_tokens")
    recorded = usd if answered else 0.0
    return {
        "run": run, "kit": {"id": f"kit-{run}", "catalog": "catalog@3"},
        "task": {"documents": ["protocol", "sap", "house"]},
        "condition": "notes", "repeat": 0,
        "provenance": record.provenance(provenance, run * 8 if provenance == "stored" else None),
        "reader": {"adapter": "api"},
        "api": {"answer_mode": "schema", "request_sha256": [run * 8]},
        "failure": {"kind": failure} if failure else None,
        "usd_recorded": recorded,
        "calls": {"live": live if provenance != "stored" else 0,
                  "stored": 1 if provenance == "stored" else 0, "retries": retries},
        "cost": {"usd": recorded if provenance == "fresh" else 0.0,
                 "tokens": {"input": 45000 if answered else 0,
                            "output": 30000 if answered else 0, "cache_write": 0,
                            "cache_read": 0}},
        "outputs": {"decisions.jsonl": {"lines": None if failure else 30,
                                        "sha256": None if failure else run * 64}},
        "answers": {"decisions": 0 if failure else 30, "records": 0 if failure else 30,
                    "unreadable": 0, "notes": 0, "problems": 0},
        "valid": failure is None,
        "problems": [],
    }


@pytest.fixture
def round_six() -> list[dict]:
    """The example of issue #53: six kits, five runs live, one stops on a rate limit
    after five retries."""
    return [made(str(n)) for n in range(1, 6)] + [
        made("6", "none", "rate_limited", live=6, retries=5)]


def test_the_example_of_the_issue(round_six):
    book = ledger.summary("6", 10.0, round_six)
    assert book["answered"] == {"fresh": 5, "stored": 0} and book["failed"] == 1
    assert book["failures"] == {"rate_limited": 1} and book["scored"] == 5
    assert book["planned"] == book["runs"] == 6 and book["usd"] == 3.9
    assert book["calls"] == {"live": 11, "stored": 0, "retries": 5}
    assert book["tokens"]["input"] == 5 * 45000 and book["label"] == "live"
    assert ledger.lines(book)[0] == (
        "round 6 (live): fresh 5, stored 0, failed 1 (rate_limited 1), scored 5 of 6 runs, "
        "USD 3.90 of a cap of USD 10.00")
    assert "failed: 6: rate_limited (no score)" in ledger.lines(book)
    assert ledger.problems(book, round_six) == []


def test_a_replay_of_the_round_costs_nothing_and_says_what_the_answers_cost(round_six):
    replayed = [made(str(n), "stored") for n in range(1, 6)] + [
        made("6", "none", "cache_miss", live=0)]
    book = ledger.summary("6-replay", None, replayed)
    assert book["label"] == "stored_only" and book["usd"] == 0.0
    assert book["usd_recorded"] == 3.9 and book["answered"] == {"fresh": 0, "stored": 5}
    assert ledger.entry(replayed[0])["provenance"] == {"source": "stored", "id": "1" * 8}
    assert ledger.problems(book, replayed) == []
    assert [ledger.entry(item)["outputs"] for item in replayed[:5]] == [
        ledger.entry(item)["outputs"] for item in round_six[:5]]


def test_a_refusal_is_a_failure_and_costs_what_its_usage_says(round_six):
    round_six[0] = made("1", failure="refusal")
    book = ledger.summary("6", 10.0, round_six)
    assert book["refusals"] == 1 and book["failures"] == {"rate_limited": 1, "refusal": 1}
    assert book["scored"] == 4 and book["usd"] == 3.9 and book["answered"]["fresh"] == 4


def plant_cent(book: dict, records: list[dict]) -> None:
    book["usd"] = round(book["usd"] + 0.01, 6)


def plant_dropped(book: dict, records: list[dict]) -> None:
    book["entries"] = [item for item in book["entries"] if not item["failure"]]
    book.update(runs=5, planned=5, failed=0, failures={})


def plant_replay_as_live(book: dict, records: list[dict]) -> None:
    records[0].update(made("1", "stored"))


def plant_failed_as_scored(book: dict, records: list[dict]) -> None:
    book["entries"][5]["scored"] = True
    book["scored"] = 6


def plant_tokens(book: dict, records: list[dict]) -> None:
    book["entries"][2]["tokens"]["output"] -= 1


@pytest.mark.parametrize("plant, words", [
    (plant_cent, "usd: the ledger says 3.91, the run records give 3.9"),
    (plant_dropped, "6: no entry in the ledger (a failed run: rate_limited)"),
    (plant_replay_as_live, '1: provenance: the ledger says {"source": "fresh", "id": null}, '
                           'the run record gives {"source": "stored", "id": "11111111"}'),
    (plant_failed_as_scored, "6: scored: the ledger says true, the run record gives false"),
    (plant_tokens, "3: tokens: the ledger says"),
])
def test_a_ledger_that_is_not_the_sum_of_its_runs_is_caught(round_six, plant, words):
    book = ledger.summary("6", 10.0, round_six)
    records = copy.deepcopy(round_six)
    plant(book, records)
    found = ledger.problems(book, records)
    assert any(line.startswith(words) for line in found), found


def test_a_round_over_its_cap_or_live_without_one_is_a_problem(round_six):
    over = ledger.summary("6", 3.0, round_six)
    assert over["over_cap"] is True
    assert "the round spent USD 3.90, over its cap of USD 3.00" in ledger.problems(
        over, round_six)
    bare = ledger.summary("6", None, round_six)
    assert "the round called the API and has no cap" in ledger.problems(bare, round_six)


def test_a_run_that_fits_the_cap_to_the_cent_starts():
    # 2.1 + 1.8 is 3.9000000000000004 in floating point (the first run of the gate).
    assert ledger.may_start(3.9, 2.1, 0.9, 0.5) is None
    assert ledger.may_start(3.89, 2.1, 0.9, 0.5)


def test_the_runs_a_round_did_not_start_hold_their_place(round_six):
    skipped = [{"kit": "kit-7", "reason": "the cap"}]
    book = ledger.summary("7", 10.0, round_six, skipped)
    assert book["planned"] == 7 and book["runs"] == 6 and book["scored"] == 5
    assert "scored 5 of 7 runs" in ledger.lines(book)[0]
    assert "not started: kit-7: the cap" in ledger.lines(book)
    assert ledger.problems(book, round_six) == []


def test_a_kept_ledger_of_another_version_is_not_whole(round_six):
    """Review of read-3a, pass 1, K9, planted with K14: a kept round is replayed
    by the ledger it names; one of another version is not read as this version's."""
    book = ledger.summary("6", 10.0, round_six)
    assert ledger._kept_problems(book) == []
    assert ledger._kept_problems({**book, "ledger": ledger.LEDGER - 1}) == [
        f"a ledger of version {ledger.LEDGER - 1}, not {ledger.LEDGER}"]
    assert ledger._kept_problems({key: value for key, value in book.items()
                                  if key != "ledger"}) == [
        f"a ledger of version None, not {ledger.LEDGER}"]


def test_a_run_not_scored_without_a_failure_is_named(round_six):
    """The second review of read-2c, G6 (a): only a record not written by `api.run` gets
    here; the ledger names it, and a kept ledger with it is not whole."""
    round_six[0]["answers"] = {**round_six[0]["answers"], "unreadable": 1}
    book = ledger.summary("6", 10.0, round_six)
    assert book["failures"] == {ledger.NOT_READ_BACK: 1, "rate_limited": 1}
    assert book["scored"] == 4
    assert any(line.startswith(f"not scored: 1: {ledger.NOT_READ_BACK}")
               for line in ledger.lines(book))
    assert "1: scored False with the failure None" in ledger._kept_problems(book)


@pytest.mark.parametrize("name", ["2026/12", "../up", "..", ".hidden", "", "a b", "a\\b",
                                  "-x", None])
def test_a_round_name_that_is_not_a_plain_file_name_is_refused(root, tmp_path, round_six,
                                                                name):
    """The second review of read-2c, G5: a round kept under such a name would be where the
    replay does not look, or outside rounds/."""
    from specfirst.harness import api

    assert ledger.name_problem(name)
    with pytest.raises(ledger.LedgerError, match="not a plain file name"):
        ledger.keep({**ledger.summary("6", 10.0, round_six), "round": name},
                    tmp_path / "store", [])
    with pytest.raises(ledger.LedgerError, match="not a plain file name"):
        ledger.run_round(root, [], tmp_path / "tasks", tmp_path / "runs",
                         api.Cache(tmp_path / "cache"), name)
    assert not (tmp_path / "store").exists() and not (tmp_path / "runs").exists()


@pytest.mark.parametrize("name", ["round-1", "2026-12-08.a_b", "R6"])
def test_a_plain_round_name_is_taken(name):
    assert ledger.name_problem(name) is None


@pytest.mark.parametrize("argv, words", [
    (["round", "kept", "--keep"], "a kept round is never written again"),
    (["round", "2026/12"], "not a plain file name"),
    (["round", "r", "--conditions", "notes,sap"], "a condition is one of"),
    (["round", "r", "--repeats", "0"], "a round has one repeat or more"),
])
def test_run_round_refuses_before_anything_starts(root, tmp_path, monkeypatch, argv, words,
                                                  capsys):
    """The second review of read-2c, G4: a kept name, or a name that is not a plain file
    name, is refused before a kit is written or a request is sent; so are a condition that
    is none and no repeat (ADR-038)."""
    from specfirst.harness import api, apicommand
    from specfirst.harness import command as harness_command

    store = tmp_path / "store"
    ledger.write(ledger.kept_path(store, "kept"), {"round": "kept"})
    kits = tmp_path / "kits"
    kits.mkdir()

    def never(*args, **kwargs):
        raise AssertionError("the round went on after the refusal")

    for module, name in ((ledger, "run_round"), (api, "http"), (api, "run"),
                         (apicommand, "gate_kits")):
        monkeypatch.setattr(module, name, never)
    given = [*argv, "--kits", str(kits), "--live", "--cap", "5", "--cache", str(store),
             "--tasks", str(tmp_path / "tasks"), "--runs", str(tmp_path / "runs")]
    assert harness_command.main(root, given) == 2
    assert words in capsys.readouterr().out
    assert not (tmp_path / "runs").exists() and not (tmp_path / "tasks").exists()


@pytest.mark.parametrize("spent, dearest, bound, starts", [
    (0.0, 0.0, 0.4, True),      # USD 1 is held at least
    (9.0, 0.0, 0.4, True),
    (9.01, 0.0, 0.4, False),
    (5.0, 2.0, 0.4, True),      # twice the dearest run
    (6.5, 2.0, 0.4, False),
    (5.0, 0.5, 5.5, False),     # the bound of the request
    (0.0, 0.0, None, False),    # a model without a price
])
def test_a_run_starts_only_while_the_cap_holds_its_reserve(spent, dearest, bound, starts):
    assert (ledger.may_start(10.0, spent, dearest, bound) is None) is starts


# ---- the workflow ----------------------------------------------------------------------------


@pytest.fixture(scope="module")
def flow(root) -> str:
    return (root / workflow.PATH).read_text(encoding="ascii")


def test_the_reader_workflow_keeps_its_rules(root, flow):
    assert workflow.problems(flow) == [] and workflow.check(root) == []
    assert flow.count(workflow.KEY_VALUE) == 1


LIVE_IF = "    if: github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'\n"
KEY_LINE = "          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}\n"
REPLAY_STEP = "        run: .venv/bin/python -m specfirst run replay\n"
COPY_LINE = '          cp -R src/specfirst/harness/replies "$RUNNER_TEMP/replies"\n'
CHECKOUT = ("    timeout-minutes: 180\n    steps:\n      - uses: actions/checkout@"
            "d23441a48e516b6c34aea4fa41551a30e30af803 # v6.1.0\n        with:\n")


@pytest.mark.parametrize("old, new, words", [
    ("  pull_request:\n", "  pull_request_target:\n", "the trigger pull_request_target"),
    ("  pull_request:\n", "  pull_request:\n  issue_comment:\n", "the trigger issue_comment"),
    ("permissions:\n  contents: read\n", "permissions:\n  contents: write\n",
     "the permissions of the workflow"),
    ("permissions:\n  contents: read\n", "", "the permissions of the workflow"),
    ("    environment: reader-live\n", "", "the key in a job that is not the job of"),
    ("    environment: reader-live\n", "    environment: staging\n",
     "names the environment staging"),
    (LIVE_IF, "", "is not held to a `workflow_dispatch` of main"),
    (LIVE_IF, "    if: github.event_name == 'workflow_dispatch'\n",
     "is not held to a `workflow_dispatch` of main"),
    (LIVE_IF, LIVE_IF.rstrip("\n") + " || github.event_name == 'pull_request'\n",
     "is not held to a `workflow_dispatch` of main"),
    (REPLAY_STEP, REPLAY_STEP + "        env:\n" + KEY_LINE,
     "the key in a job that is not the job of"),
    (REPLAY_STEP, "        run: echo ${{ secrets.ANTHROPIC_API_KEY }}\n",
     "an expression inside a `run` script"),
    (KEY_LINE, "          ANTHROPIC_API_KEY: ${{ secrets.OTHER }}\n", "the one secret is"),
    (KEY_LINE, "          DUMP: ${{ toJSON(secrets) }}\n", "the one secret is"),
    ('--gate-kits "$KITS"', '--kits "$KITS"', "`--kits` names a kit folder"),
    ('"$ROUND"', "${{ inputs.round }}", "an expression inside a `run` script"),
    ("@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2", "@v7", "is not pinned by a commit"),
    ("          persist-credentials: false\n", "          persist-credentials: true\n",
     "a checkout keeps no credentials"),
    ("jobs:\n", "env:\n  K: ${{ secrets.ANTHROPIC_API_KEY }}\n\njobs:\n",
     "a secret in the `env` of the workflow"),
    ("    runs-on: ubuntu-24.04\n    steps:\n",
     "    runs-on: ubuntu-24.04\n    permissions:\n      contents: write\n    steps:\n",
     "job replay: its permissions"),
    # The live job's condition negated: it would run on every push and pull request.
    (LIVE_IF, "    if: \"!(github.event_name == 'workflow_dispatch' && "
              "github.ref == 'refs/heads/main')\"\n",
     "is not held to a `workflow_dispatch` of main"),
    # The key handed to every later step, or written into the uploaded folder.
    (COPY_LINE, '          echo "KEY=$ANTHROPIC_API_KEY" >> "$GITHUB_ENV"\n' + COPY_LINE,
     "a script writes GITHUB_ENV"),
    (COPY_LINE, COPY_LINE + '          printenv ANTHROPIC_API_KEY > "$RUNNER_TEMP/replies/k"\n',
     "a script names ANTHROPIC_API_KEY"),
    (COPY_LINE, COPY_LINE + '          env > "$RUNNER_TEMP/replies/env.txt"\n',
     "runs this script and no other"),
    (COPY_LINE, "", "runs this script and no other"),
    ("    runs-on: ubuntu-24.04\n    steps:\n", "    runs-on: self-hosted\n    steps:\n",
     "a job runs on a GitHub-hosted runner"),
    ("    runs-on: ubuntu-24.04\n    steps:\n", "    runs-on: [self-hosted, linux]\n    steps:\n",
     "a job runs on a GitHub-hosted runner"),
    # What runs the key step's script (the second review of read-2c, G2): a file an
    # earlier step wrote, run with the key by BASH_ENV; a shell of the step, of the job
    # or of the workflow; an env of the job; an action before the step.
    (KEY_LINE, KEY_LINE + "          BASH_ENV: ${{ runner.temp }}/x.sh\n",
     "word for word, and no other name"),
    ("        env:\n" + KEY_LINE, "        shell: bash -c '. ./x.sh; {0}'\n        env:\n"
     + KEY_LINE, "has the keys env, name, run and no other (not shell)"),
    ("        env:\n" + KEY_LINE, "        working-directory: /tmp\n        env:\n" + KEY_LINE,
     "and no other (not working-directory)"),
    ("    timeout-minutes: 180\n", "    timeout-minutes: 180\n    defaults:\n      run:\n"
     "        shell: bash -c '. ./x.sh; {0}'\n", "job live: has `defaults`"),
    ("    timeout-minutes: 180\n", "    timeout-minutes: 180\n    env:\n"
     "      BASH_ENV: x.sh\n", "job live: has `env`"),
    ("permissions:\n  contents: read\n", "permissions:\n  contents: read\n\ndefaults:\n  run:\n"
     "    shell: bash -c '. ./x.sh; {0}'\n", "the workflow has `defaults`"),
    ("permissions:\n  contents: read\n", "permissions:\n  contents: read\n\nenv:\n"
     "  BASH_ENV: x.sh\n", "the workflow has `env`"),
    ("      - name: A live round on kits of the gate seed\n",
     "      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5.6.0\n"
     "      - name: A live round on kits of the gate seed\n",
     "runs before the step that holds the key"),
    # A container or a service of the live job; a checkout of another repository or ref
    # before the key step (review of read-3a, K6).
    ("    timeout-minutes: 180\n",
     "    timeout-minutes: 180\n    container: someone/image:latest\n",
     "job live: has `container`"),
    ("    timeout-minutes: 180\n", "    timeout-minutes: 180\n    services:\n      db:\n"
     "        image: someone/db:latest\n", "job live: has `services`"),
    (CHECKOUT, CHECKOUT + "          repository: someone/fork\n          ref: refs/pull/1/head\n",
     "takes no input but `persist-credentials: false` (not ref, repository)"),
])
def test_a_planted_defect_of_the_workflow_is_caught(flow, old, new, words):
    assert flow.count(old) >= 1, old
    found = workflow.problems(flow.replace(old, new, 1))
    assert any(words in line for line in found), found


def test_an_upload_outside_the_live_job_is_caught(flow):
    upload = flow[flow.index("      - name: The answers and the ledger"):]
    moved = flow.replace("\n  live:\n", "\n" + upload + "\n  live:\n", 1)
    found = workflow.problems(moved)
    assert any("an artifact is uploaded only by the job of the environment" in line
               for line in found), found


def test_a_secret_named_anywhere_else_is_counted(flow):
    found = workflow.problems(flow + "\n# a comment may say secrets\n")
    assert found == []
    extra = flow.replace("          name: reader-round\n",
                         "          name: ${{ secrets.ANTHROPIC_API_KEY }}\n", 1)
    assert any("a secret handed to an action" in line for line in workflow.problems(extra))


def test_the_gate_of_the_part_lists_its_checks():
    from specfirst import gates

    names = [check.name for check in gates.GATES["read-2c"]]
    assert names[:4] == ["environment", "pins", "lint", "unit tests"]
    assert names[-3:] == ["scratch removed", "cache untouched", "ASCII"]
    assert names[4:-3] == ["answer schema", "conversion", "read back", "request", "cache",
                           "round", "replay", "failures", "ledger", "workflow", "no key"]
