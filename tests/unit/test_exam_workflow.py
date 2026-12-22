"""The rules of .github/workflows/exam.yml (issue #57; docs/decisions/ADR-041.md): the
committed file passes, and each plant breaks one rule that `problems` names (R5)."""

from __future__ import annotations

import pytest
import yaml

from specfirst.exam import workflow
from specfirst.paths import repo_root


def _flow() -> dict:
    return yaml.safe_load((repo_root() / workflow.PATH).read_text(encoding="ascii"))


def _text(flow: dict) -> str:
    return yaml.safe_dump(flow, sort_keys=False)


def _steps(flow: dict) -> list[dict]:
    return flow["jobs"]["exam"]["steps"]


def _step(flow: dict, words: str) -> dict:
    return next(step for step in _steps(flow) if words in str(step.get("run") or ""))


def test_the_committed_workflow_keeps_its_rules():
    assert workflow.check(repo_root()) == []
    assert workflow.problems(_text(_flow())) == []


def test_neither_exam_kits_nor_a_script_of_the_job_reaches_allow_test_only():
    """ADR-041, the amendment of 2026-12-13: `job.write_kits(allow_test_only=True)` is the
    gate exam-2's way for its throwaway seed. The command line `exam kits` has no option
    that reaches it, and no script of exam.yml passes it; each plant is found (R5)."""
    source = (repo_root() / workflow.COMMAND).read_text(encoding="ascii")
    text = (repo_root() / workflow.PATH).read_text(encoding="ascii")
    assert workflow.test_only_words(source, (*workflow.RUN_SCRIPTS, text)) == []
    call = "round_text=args.round, mask=mask)"
    option = 'p_kits.add_argument("--freeze"'
    planted = {
        "an option of exam kits": source.replace(
            option, 'p_kits.add_argument("--allow-test-only", action="store_true")\n'
            "    " + option),
        "the keyword in the call": source.replace(call, call[:-1] + ", allow_test_only=True)"),
    }
    for name, changed in planted.items():
        assert changed != source, name
        assert workflow.test_only_words(changed, workflow.RUN_SCRIPTS), name
    scripts = (workflow.KITS_SCRIPT.replace("--mask-fd 3", "--mask-fd 3 --allow-test-only"),
               ".venv/bin/python -c 'from specfirst.exam import job; "
               "job.write_kits(allow_test_only=True)'\n")
    for script in scripts:
        assert script not in workflow.RUN_SCRIPTS
        assert workflow.test_only_words(source, (script,)), script


SEALGATE = "src/specfirst/exam/sealgate.py"
JOB = "src/specfirst/exam/job.py"
ROUNDS = "src/specfirst/score/rounds.py"


@pytest.fixture(scope="module")
def sources() -> dict[str, str]:
    return workflow.package_sources(repo_root())


def _planted(sources: dict[str, str], path: str, old: str, new: str) -> list[str]:
    """What the guard says of the module `path` with `old` (there once) written as `new`
    (each module is held alone, so the rest of the package need not be read again)."""
    assert sources[path].count(old) == 1, (path, old)
    return workflow.test_only_problems({path: sources[path].replace(old, new)})


def test_the_package_reaches_allow_test_only_where_the_gate_does_and_nowhere_else(sources):
    """i57.test-only-guard-ast (ADR-041, amendment of read-3d): the four guarded functions
    are called by their own names in every module of the package, and only the gate exam-2
    passes `allow_test_only`."""
    assert {SEALGATE, JOB, ROUNDS, workflow.COMMAND} <= set(sources) and len(sources) > 100
    assert workflow.test_only_problems(sources) == []


def test_the_gates_driver_gives_the_keyword_as_a_constant(sources):
    """The driver passes the keyword as the constant True, never from an input the workflow
    could set: an environment variable, its argument, a file (the base session's condition of
    2026-12-13); and it has one call of each function it uses, so no input chooses between
    two constant calls (review T11 of exam-testonly)."""
    kits, record = "allow_test_only=True)  # a constant", "allow_test_only=True)\n    if given"
    for constant, rest in ((kits, "  # a constant"), (record, "\n    if given")):
        for read in ('os.environ.get("SPECFIRST_ALLOW_TEST_ONLY") == "1"',
                     'given.get("allow_test_only") is True', "bool(step)", "1",
                     'Path(given["state"], "allow-test-only").exists()'):
            assert _planted(sources, SEALGATE, constant, f"allow_test_only={read}){rest}"), read
        assert _planted(sources, SEALGATE, constant, f"**extra){rest}")
    two = ('elif step == "round":\n',
           'elif step == "kits-2":\n    code = job.write_kits(root, "a", Path("b"), None, print)\n'
           'elif step == "round":\n')
    assert _planted(sources, SEALGATE, *two)
    assert _planted(sources, SEALGATE, 'if step == "kits":\n',
                    'write = job.write_kits\nif step == "kits":\n')


def test_no_other_call_or_name_of_the_package_reaches_allow_test_only(sources):
    """Plants of the misses of the guard before read-3d (reviews T3 and T11 of exam-testonly)
    and of the new functions: the keyword or `**` in a call anywhere, a function bound to
    another name, handed to functools.partial or imported and handed on, a helper of job.py,
    a default that is not False."""
    command = workflow.COMMAND
    call = "round_text=args.round, mask=mask)"
    for new in (", allow_test_only=True)", ", allow_test_only=args.freeze)", ", **extra)"):
        assert _planted(sources, command, call, call[:-1] + new), new
    other = "src/specfirst/exam/another.py"
    for text in (
            "from specfirst.exam import job\nwrite = job.write_kits\n",
            "import functools\nfrom specfirst.exam import job\n"
            "write = functools.partial(job.write_kits, allow_test_only=True)\n",
            "from specfirst.exam.job import write_kits as write\n"
            "write(1, allow_test_only=True)\n",
            "from specfirst.exam.job import refusals\nfound = [refusals]\n",
            "import specfirst.exam.job\nspecfirst.exam.job.record_round(1, **{})\n",
            "import specfirst.exam.job as j\ndef f():\n    return j.record_round\n",
            "from . import job\njob.write_kits(1, allow_test_only=True)\n",
            "from .job import *\n",
            "from specfirst.score import rounds\n"
            "rounds.make(1, 2, 3, [], allow_test_only=True)\n",
            "from ..score.rounds import make\nmap(make, [])\n",
            "def f(call):\n    call(allow_test_only=True)\n",
            "allow_test_only = True\n"):
        assert workflow.test_only_problems({other: text}), text
    # Functions of the same names of other modules, and plain calls, are no problem.
    for text in (
            "from specfirst.score import gate\nwrite = gate.write_kits\n",
            "from specfirst.exam import job\njob.write_kits(1, 2, 3, None, print)\n",
            "def write_kits(x):\n    return x\nkits = write_kits\n",
            "from specfirst.engines import refusals\nheld = [refusals]\n",
            "from specfirst.exam.job import write_kits\nwrite_kits(1, 2, 3, None, print)\n"):
        assert workflow.test_only_problems({other: text}) == [], text
    # Inside the guarded functions the keyword is handed on as it came, and is False.
    assert _planted(sources, JOB, 'entry.get("freeze"), allow_test_only=allow_test_only)',
                    'entry.get("freeze"), allow_test_only=True)')
    assert _planted(sources, JOB, 'kit_sets="seeds", allow_test_only=allow_test_only)',
                    'kit_sets="seeds", allow_test_only=bool(freeze))')
    for path, defined in ((JOB, 3), (ROUNDS, 1)):
        assert sources[path].count("allow_test_only: bool = False") == defined
        for keyword in ("allow_test_only: bool = True", "allow_test_only: bool"):
            changed = sources[path].replace("allow_test_only: bool = False", keyword, 1)
            assert workflow.test_only_problems({path: changed}), (path, keyword)
    # The in-process call of the check "refusals" is one, and in that check.
    assert _planted(sources, SEALGATE, "def refusals_check(", "def other_check(")


def _set(path, value):
    def plant(flow):
        target = flow
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return plant


def _second_job(flow):
    flow["jobs"]["other"] = {"runs-on": "ubuntu-24.04", "steps": [{"run": "true",
                                                                   "shell": "bash"}]}


def _upload(flow):
    _steps(flow).append({"uses": "actions/upload-artifact@" + "c" * 40,
                         "with": {"path": "kits"}})


def _upload_of(key, value):
    def plant(flow):
        if value is None:
            _steps(flow)[-1].pop(key)
        else:
            _steps(flow)[-1][key] = value
    return plant


def _no_upload(flow):
    _steps(flow).pop()


def _upload_not_last(flow):
    steps = _steps(flow)
    steps.insert(len(steps) - 2, steps.pop())


def _records_elsewhere(flow):
    _step(flow, "exam check")["run"] += 'ls "$RUNNER_TEMP/rounds"' + chr(10)


def _key_in_record_step(flow):
    _step(flow, "exam record")["env"]["SPECFIRST_SEED_KEY"] = (
        "${{ secrets.SPECFIRST_SEED_KEY }}")


def _unpinned(flow):
    _steps(flow)[0]["uses"] = "actions/checkout@v6"


def _keeps_credentials(flow):
    _steps(flow)[0]["with"] = {}


def _another_action(flow):
    _steps(flow).append({"uses": "some/action@" + "d" * 40})


def _with_secret(flow):
    _steps(flow).append({"uses": "actions/checkout@" + "e" * 40,
                         "with": {"persist-credentials": False,
                                  "token": "${{ secrets.SPECFIRST_SEED_KEY }}"}})


def _no_bash(flow):
    _step(flow, "exam kits").pop("shell")


def _expression(flow):
    step = _step(flow, "exam check")
    step["run"] += 'echo "${{ inputs.seed }}"\n'


def _names_key(flow):
    _step(flow, "exam check")["run"] += 'echo "$SPECFIRST_SEED_KEY" | wc -c\n'


def _hands_on(flow):
    _step(flow, "exam check")["run"] += 'echo "x=1" >> "$GITHUB_ENV"\n'


def _wrong_secret_name(flow):
    step = _step(flow, "exam kits")
    step["env"]["KEY"] = step["env"].pop("SPECFIRST_SEED_KEY")


def _key_in_another_script(flow):
    _step(flow, "exam check")["env"] = {"SPECFIRST_SEED_KEY":
                                        "${{ secrets.SPECFIRST_SEED_KEY }}"}


def _both_keys(flow):
    _step(flow, "exam kits")["env"]["ANTHROPIC_API_KEY"] = "${{ secrets.ANTHROPIC_API_KEY }}"


def _job_env(flow):
    flow["jobs"]["exam"]["env"] = {"K": "${{ secrets.SPECFIRST_SEED_KEY }}"}


def _changed_script(flow):
    _step(flow, "exam kits")["run"] = _step(flow, "exam kits")["run"].replace(
        "2>&1 | tee", "2>&1 | tee /dev/stderr | tee")


# Review F7 of exam-2: what hands the key of the seeds to other code.
def _checkout(**changes):
    def plant(flow):
        _steps(flow)[0]["with"] = {**_steps(flow)[0]["with"], **changes}
    return plant


def _no_history(flow):
    _steps(flow)[0]["with"].pop("fetch-depth")


def _step_key(words, key, value):
    def plant(flow):
        _step(flow, words)[key] = value
    return plant


def _records_by_braces(flow):
    _step(flow, "exam round")["run"] += 'cp -R "$RUNNER_TEMP/kits" "${RUNNER_TEMP}/rounds"\n'


def _records_from_the_folder(flow):
    _step(flow, "exam round")["run"] += 'cd "$RUNNER_TEMP" && cp -R kits rounds\n'


# Review F8 of exam-2: the seed's mask commands past the log file.
def _masks_in_the_log(flow):
    _step(flow, "exam kits")["run"] = _step(flow, "exam kits")["run"].replace(
        " --mask-fd 3", "")


def _a_new_script(flow):
    _steps(flow).insert(2, {"name": "x", "shell": "bash", "run": "echo hello\n"})


# Review P2-F1 of exam-2: a variable that brings other code or another state into a step.
def _kits_env(name, value):
    def plant(flow):
        _step(flow, "exam kits")["env"][name] = value
    return plant


def _checkout_env(flow):
    _steps(flow)[0]["env"] = {"GIT_DIR": "other"}


# Review P3-F1 of exam-2: the reviewed pins, the steps in their order.
def _pin(index, sha):
    def plant(flow):
        name = _steps(flow)[index]["uses"].split("@")[0]
        _steps(flow)[index]["uses"] = f"{name}@{sha}"
    return plant


def _second_checkout(flow):
    _steps(flow).insert(1, dict(_steps(flow)[0]))


def _no_checkout(flow):
    _steps(flow).pop(0)


def _swapped(flow):
    steps = _steps(flow)
    steps[1], steps[2] = steps[2], steps[1]


# Review P3-F2 of exam-2: bash ends a command at a line end.
def _moved_line_end(words, old, new):
    def plant(flow):
        _step(flow, words)["run"] = _step(flow, words)["run"].replace(old, new)
    return plant


PLANTS = {
    # YAML 1.1 reads the key `on` as true.
    "a push trigger": (_set([True, "push"], {"branches": ["main"]}), "by hand only"),
    "write permissions": (_set(["permissions"], {"contents": "write"}), "contents: read"),
    "job permissions": (_set(["jobs", "exam", "permissions"], "write-all"),
                        "its permissions are"),
    "no concurrency": (lambda flow: flow.pop("concurrency"), "one exam at a time"),
    "a second job": (_second_job, "2 jobs"),
    "another environment": (_set(["jobs", "exam", "environment"], "reader-live"),
                            "names the environment exam"),
    "another condition": (_set(["jobs", "exam", "if"], "github.event_name == "
                               "'workflow_dispatch'"), "word for word"),
    "self-hosted": (_set(["jobs", "exam", "runs-on"], "self-hosted"), "GitHub-hosted"),
    "a second upload": (_upload, "the one upload is the last step"),
    "an upload of the kits": (_upload_of("with", {"name": "exam-rounds", "path": "kits",
                                                   "if-no-files-found": "ignore"}),
                              "the one upload is the last step"),
    "an upload whatever the job did": (_upload_of("if", "always()"),
                                       "the one upload is the last step"),
    "an upload with an env": (_upload_of("env", {"X": "1"}), "the one upload is the last step"),
    "no upload": (_no_upload, "one of each"),
    "an upload before the log check": (_upload_not_last, "the one upload is the last step"),
    "the records named by another script": (_records_elsewhere,
                                            "named by RECORD_SCRIPT alone"),
    "a key in the record step": (_key_in_record_step, "runs one of the scripts"),
    "unpinned": (_unpinned, "not pinned"),
    "credentials": (_keeps_credentials, "the checkout's `with`"),
    "a checkout of another ref": (_checkout(ref="refs/pull/1/head"), "the checkout's `with`"),
    "a checkout of a fork": (_checkout(repository="someone/fork"), "the checkout's `with`"),
    "a checkout of the last commit only": (_no_history, "the checkout's `with`"),
    "continue-on-error on the log's check": (_step_key("exam log", "continue-on-error", True),
                                             "no continue-on-error"),
    "an `if` on the kits step": (_step_key("exam kits", "if", "always()"),
                                 "the one `if` of a step"),
    "continue-on-error on the job": (_set(["jobs", "exam", "continue-on-error"], True),
                                     "no container, services, continue-on-error"),
    "a container": (_set(["jobs", "exam", "container"], "ubuntu:24.04"), "no container"),
    "services": (_set(["jobs", "exam", "services"], {"db": {"image": "x"}}),
                 "no container, services"),
    "the records' folder in braces": (_records_by_braces, "RUN_SCRIPTS"),
    "the records' folder from its parent": (_records_from_the_folder, "RUN_SCRIPTS"),
    "the mask commands into the log file": (_masks_in_the_log, "RUN_SCRIPTS"),
    "a script of its own": (_a_new_script, "RUN_SCRIPTS"),
    "BASH_ENV in the workflow's env": (_set(["env"], {"BASH_ENV": "./x.sh"}),
                                       "no env, no defaults"),
    "a working directory for every run": (_set(["defaults"], {"run": {
        "working-directory": "other"}}), "no env, no defaults"),
    "BASH_ENV on the kits step": (_kits_env("BASH_ENV", "./x.sh"), "its `env` is"),
    "PYTHONPATH on the kits step": (_kits_env("PYTHONPATH", "other"), "its `env` is"),
    "LD_PRELOAD on the kits step": (_kits_env("LD_PRELOAD", "x.so"), "its `env` is"),
    "SPECFIRST_ROOT on the kits step": (_kits_env("SPECFIRST_ROOT", "other"), "its `env` is"),
    "an env on the record step": (_step_key("exam record", "env", {"ROUND": "1"}),
                                  "its `env` is"),
    "an env on the checkout": (_checkout_env, "an action's step of the exam has no `env`"),
    "the checkout pinned to another commit": (_pin(0, "1" * 40), "not a reviewed pin"),
    "the upload pinned to another commit": (_pin(-1, "2" * 40), "not a reviewed pin"),
    "a second checkout": (_second_checkout, "its steps are STEPS"),
    "no checkout": (_no_checkout, "its steps are STEPS"),
    "two scripts swapped": (_swapped, "in order, each once"),
    "`exec 3>&1` joined to the next line": (
        _moved_line_end("exam kits", "exec 3>&1\n", "exec 3>&1 "), "character for character"),
    "a line end before the tee of the kits": (
        _moved_line_end("exam kits", " \\\n  2>&1 | tee", "\n  2>&1 | tee"),
        "character for character"),
    "a line end before the tee of the round": (
        _moved_line_end("exam round", " 2>&1 | tee", "\n2>&1 | tee"),
        "character for character"),
    "a line end before the tee of the record": (
        _moved_line_end("exam record", " 2>&1 | tee", "\n2>&1 | tee"),
        "character for character"),
    "another action": (_another_action, "the job runs a checkout, scripts and the upload"),
    "a secret to an action": (_with_secret, "a secret handed to an action"),
    "no bash": (_no_bash, "`shell: bash`"),
    "an expression": (_expression, "an expression inside a `run` script"),
    "a script names a key": (_names_key, "a script names SPECFIRST_SEED_KEY"),
    "GITHUB_ENV": (_hands_on, "writes GITHUB_ENV"),
    "a secret under another name": (_wrong_secret_name, "`KEY: ${{ secrets."),
    "the key in another script": (_key_in_another_script, "runs one of the scripts"),
    "both keys": (_both_keys, "no step holds both keys"),
    "a secret in the job's env": (_job_env, "a secret in the `env` of the job"),
    "a changed script": (_changed_script, "runs one of the scripts"),
}


@pytest.mark.parametrize("name", sorted(PLANTS))
def test_each_plant_is_found(name):
    flow = _flow()
    plant, expected = PLANTS[name]
    plant(flow)
    found = workflow.problems(_text(flow))
    assert any(expected in line for line in found), found
