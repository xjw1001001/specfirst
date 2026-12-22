"""The shape of the exam's workflow (issue #57; docs/decisions/ADR-041.md).

`.github/workflows/exam.yml` opens a sealed seed and calls the API. `problems`
holds the file to the rules that keep both keys, the seeds and the kits from
any other job, script or artifact:

- the one trigger is `workflow_dispatch`; the workflow's permissions are
  `contents: read`, and no job widens them; one exam at a time (`concurrency`
  group `exam`, never cancelled);
- the workflow has no key but TOP_KEYS (no `env`, no `defaults`);
- one job, on a GitHub-hosted runner, that names the protected environment
  `exam` and whose `if` is, word for word, a `workflow_dispatch` of main; a job
  has no key but JOB_KEYS (no `container`, `services`, `continue-on-error`,
  `strategy`, `defaults` or `env`), a step none but STEP_KEYS, and the one `if` of
  a step is `always()` on the step of the log's check;
- the steps are STEPS, in that order, each once: the checkout (CHECKOUT_USES), the
  scripts, the upload (UPLOAD_USES); an action is the reviewed pin itself, not any
  commit SHA (a SHA may name a fork's commit); the checkout's `with` is CHECKOUT_WITH
  word for word (no other `ref` or `repository`, no credentials kept, the whole
  history for `exam check --history`);
- the `run` scripts are RUN_SCRIPTS, character for character (bash ends a command at
  a line end: a moved line end changes what a script does), in that order, each once: no
  other code runs in the job, and nothing but RECORD_SCRIPT writes the folder of the
  records; the `env` of each is the one ENVS gives it, word for word, and an action's
  step has none, so no variable (BASH_ENV, PYTHONPATH, LD_PRELOAD, SPECFIRST_ROOT, ...)
  brings other code or another state into a step;
- what leaves the runner is the log, held to counts, and the round records of #47
  (`exam record`, after their content check): one upload, the last step, on success
  alone (no `if`), of the folder of the records only (UPLOAD_WITH), which no script but
  RECORD_SCRIPT names, run once and without a secret;
- each secret is named in the `env` of the `run` steps of SCRIPTS that may hold
  it, and nowhere else: the key of the seeds in the step that writes the kits
  and in the step that checks the log, the key of the API in the step of the
  reader; no step holds both;
- every step runs with `shell: bash` (so `pipefail` holds), its script is the
  one SCRIPTS gives for its secret, no script holds an expression (an input
  reaches it through `env`), names a key's variable, or writes `GITHUB_ENV`,
  `GITHUB_OUTPUT` or `GITHUB_PATH`;
- each script of the exam's own tees its output into `$RUNNER_TEMP/exam.log`, which
  the step of LOG_SCRIPT holds to the content check; the kits step sends the mask
  commands of the seed to descriptor 3 (`exec 3>&1`, `--mask-fd 3`), which reaches
  the runner and not that file. Outside the check stay the lines of the runner and of
  the actions (checkout, upload) and of SETUP_SCRIPT (pip, quiet).

That the environment exists, has the owner as required reviewer and holds the
secrets is the owner's setting, which no file shows (docs/exam.md).
"""

from __future__ import annotations

import ast
from collections.abc import Iterable, Mapping
from pathlib import Path

import yaml

from specfirst.harness.workflow import (
    CHECKOUT,
    EXPRESSION,
    HANDED_ON,
    HOSTED,
    LIVE_IF,
    PINNED,
    READ_ONLY,
    SECRETS,
    UPLOAD,
    _environment,
    _words,
)

PATH = ".github/workflows/exam.yml"
COMMAND = "src/specfirst/exam/command.py"  # the command line `exam kits` and its call
ENVIRONMENT = "exam"
SEED_KEY = "SPECFIRST_SEED_KEY"
API_KEY = "ANTHROPIC_API_KEY"
CONCURRENCY = {"group": "exam", "cancel-in-progress": False}
OK = (f"{PATH}: the key of the exam only in the step of the environment {ENVIRONMENT}, "
      "every action pinned, counts only")
TOP_KEYS = ("name", "on", "permissions", "concurrency", "jobs")
JOB_KEYS = ("if", "runs-on", "environment", "timeout-minutes", "permissions", "steps")
STEP_KEYS = ("name", "uses", "with", "shell", "env", "run", "if")
CHECKOUT_WITH = {"persist-credentials": False, "fetch-depth": 0}
# The reviewed pins (a change of one is a change of this file, reviewed as such).
CHECKOUT_USES = "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"  # v6.1.0
UPLOAD_USES = "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"  # v7.0.2
SETUP_SCRIPT = (
    'python3 --version\n'
    'python3 -m venv .venv\n'
    '.venv/bin/python -m pip install --quiet --disable-pip-version-check --no-deps \\\n'
    '  --require-hashes --only-binary=:all: -r env/requirements.lock\n'
    '.venv/bin/python -m pip install --quiet --disable-pip-version-check --no-deps \\\n'
    '  --no-build-isolation -e .\n')
CHECK_SCRIPT = (
    '.venv/bin/python -m specfirst exam check --history 2>&1 | tee -a "$RUNNER_TEMP/exam.log"\n'
    '.venv/bin/python -m specfirst exam workflow 2>&1 | tee -a "$RUNNER_TEMP/exam.log"\n')
KITS_SCRIPT = (
    'exec 3>&1\n'
    '.venv/bin/python -m specfirst exam kits "$SEED" --round "$ROUND" \\\n'
    '  ${FREEZE:+--freeze "$FREEZE"} --out "$RUNNER_TEMP/kits" --mask-fd 3 \\\n'
    '  2>&1 | tee -a "$RUNNER_TEMP/exam.log"\n')
ROUND_SCRIPT = (
    '.venv/bin/python -m specfirst exam round "$ROUND" --kits "$RUNNER_TEMP/kits" \\\n'
    '  --work "$RUNNER_TEMP/work" --cap "$CAP_USD" 2>&1 | tee -a "$RUNNER_TEMP/exam.log"\n')
RECORD_SCRIPT = (
    '.venv/bin/python -m specfirst exam record "$ROUND" --kits "$RUNNER_TEMP/kits" \\\n'
    '  --work "$RUNNER_TEMP/work" --out "$RUNNER_TEMP/rounds" \\\n'
    '  ${FREEZE:+--freeze "$FREEZE"} 2>&1 | tee -a "$RUNNER_TEMP/exam.log"\n')
RECORDS = "RUNNER_TEMP/rounds"
UPLOAD_WITH = {"name": "exam-rounds", "path": "${{ runner.temp }}/rounds",
               "if-no-files-found": "ignore"}
LOG_SCRIPT = (
    'touch "$RUNNER_TEMP/exam.log"\n'
    'mkdir -p "$RUNNER_TEMP/kits"\n'
    '.venv/bin/python -m specfirst exam log "$RUNNER_TEMP/exam.log" --seed "$SEED" \\\n'
    '  --kits "$RUNNER_TEMP/kits"\n')
# The secret each script may hold, and the scripts that may hold it.
SCRIPTS = {SEED_KEY: (KITS_SCRIPT, LOG_SCRIPT), API_KEY: (ROUND_SCRIPT,)}
# Every `run` script of the job, in order.
RUN_SCRIPTS = (SETUP_SCRIPT, CHECK_SCRIPT, KITS_SCRIPT, ROUND_SCRIPT, RECORD_SCRIPT,
               LOG_SCRIPT)
# Every step of the job, in order: its action (`uses`) or its script (`run`).
STEPS = (CHECKOUT_USES, *RUN_SCRIPTS, UPLOAD_USES)
_INPUT = "${{{{ inputs.{} }}}}"
# The `env` of each script, key for key and value for value (none: no `env`).
ENVS = {
    KITS_SCRIPT: {SEED_KEY: "${{ secrets.SPECFIRST_SEED_KEY }}", "SEED": _INPUT.format("seed"),
                  "ROUND": _INPUT.format("round"), "FREEZE": _INPUT.format("freeze")},
    ROUND_SCRIPT: {API_KEY: "${{ secrets.ANTHROPIC_API_KEY }}",
                   "ROUND": _INPUT.format("round"), "CAP_USD": _INPUT.format("cap_usd")},
    RECORD_SCRIPT: {"ROUND": _INPUT.format("round"), "FREEZE": _INPUT.format("freeze")},
    LOG_SCRIPT: {SEED_KEY: "${{ secrets.SPECFIRST_SEED_KEY }}", "SEED": _INPUT.format("seed")},
}


def _value(name: str) -> str:
    return "${{ secrets." + name + " }}"


def problems(text: str) -> list[str]:
    """Why a workflow text is not the exam's workflow as the rules above want it."""
    try:
        flow = yaml.safe_load(text)
    except yaml.YAMLError as error:
        return [f"not YAML: {error}"]
    if not isinstance(flow, dict) or not isinstance(flow.get("jobs"), dict):
        return ["not a workflow: no `jobs`"]
    found = []
    extra = sorted(str(key) for key in flow
                   if ("on" if key is True else key) not in TOP_KEYS)
    if extra:
        found.append(f"the workflow has the keys {', '.join(extra)}; it has "
                     f"{', '.join(TOP_KEYS)} only (no env, no defaults)")
    triggers = flow.get("on", flow.get(True))  # YAML 1.1 reads the key `on` as true
    names = [triggers] if isinstance(triggers, str) else list(triggers or [])
    if names != ["workflow_dispatch"]:
        found.append(f"the triggers are {names}; the exam starts by hand only "
                     "(workflow_dispatch)")
    if flow.get("permissions") != READ_ONLY:
        found.append("the permissions of the workflow are `contents: read`, not "
                     f"{flow.get('permissions')!r}")
    if flow.get("concurrency") != CONCURRENCY:
        found.append(f"one exam at a time: `concurrency` is {CONCURRENCY}")
    if flow.get("env") and SECRETS.search(str(flow["env"])):
        found.append("a secret in the `env` of the workflow: every job would get it")
    if len(flow["jobs"]) != 1:
        found.append(f"{len(flow['jobs'])} jobs; the exam is one job")
    allowed = 0
    for job_id, job in flow["jobs"].items():
        where = f"job {job_id}"
        if not isinstance(job, dict):
            found.append(f"{where}: not a job")
            continue
        if "uses" in job:
            found.append(f"{where}: calls another workflow; its secrets cannot be seen here")
        if "permissions" in job and job["permissions"] != READ_ONLY:
            found.append(f"{where}: its permissions are `contents: read`")
        if _environment(job) != ENVIRONMENT or _words(str(job.get("if") or "")) != LIVE_IF:
            found.append(f"{where}: names the environment {ENVIRONMENT} and is held to a "
                         f"`workflow_dispatch` of main (`if: {LIVE_IF}`, word for word)")
        if not HOSTED.match(str(job.get("runs-on"))):
            found.append(f"{where}: runs on {job.get('runs-on')!r}; a GitHub-hosted runner "
                         "only")
        if SECRETS.search(str(job.get("env") or "")):
            found.append(f"{where}: a secret in the `env` of the job: every step would get it")
        extra = sorted(str(key) for key in job if key not in JOB_KEYS)
        if extra:
            found.append(f"{where}: the keys {', '.join(extra)}; a job of the exam has "
                         f"{', '.join(JOB_KEYS)} only (no container, services, "
                         "continue-on-error, strategy, defaults or env)")
        steps = job.get("steps") or []
        scripts = [step.get("run") for step in steps if isinstance(step, dict) and "run" in step]
        if scripts != list(RUN_SCRIPTS):
            found.append(f"{where}: its `run` scripts are RUN_SCRIPTS of "
                         "specfirst.exam.workflow, character for character, in order, each "
                         "once: no other code runs beside the keys, and no line end moves")
        shape = [step.get("uses", step.get("run")) if isinstance(step, dict) else None
                 for step in steps]
        if shape != list(STEPS):
            found.append(f"{where}: its steps are STEPS of specfirst.exam.workflow, in "
                         f"order, each once: the checkout {CHECKOUT_USES}, the scripts, the "
                         f"upload {UPLOAD_USES}; no other action, pin or step")
        uploads = records = 0
        for number, step in enumerate(steps, start=1):
            at = f"{where}, step {number}"
            if not isinstance(step, dict):
                found.append(f"{at}: not a step")
                continue
            uses = step.get("uses")
            extra = sorted(str(key) for key in step if key not in STEP_KEYS)
            if extra:
                found.append(f"{at}: the keys {', '.join(extra)}; a step of the exam has "
                             f"{', '.join(STEP_KEYS)} only (no continue-on-error)")
            if "if" in step and (step.get("if") != "always()" or step.get("run") != LOG_SCRIPT):
                found.append(f"{at}: the one `if` of a step is `always()`, on the step of "
                             "the log's check")
            if uses is not None and not PINNED.match(str(uses)):
                found.append(f"{at}: the action {uses} is not pinned by a commit SHA")
            elif uses is not None and uses not in (CHECKOUT_USES, UPLOAD_USES):
                found.append(f"{at}: the action {uses} is not a reviewed pin "
                             f"({CHECKOUT_USES} or {UPLOAD_USES}): a commit SHA may name a "
                             "fork's commit")
            if "run" in step:
                expected = ENVS.get(step.get("run"))
                if (step.get("env") or None) != expected:
                    found.append(f"{at}: its `env` is {expected or 'none'}, word for word: "
                                 "no other variable (BASH_ENV, PYTHONPATH, LD_PRELOAD, "
                                 "SPECFIRST_ROOT, ...) reaches a step of the exam")
            elif "env" in step:
                found.append(f"{at}: an action's step of the exam has no `env`")
            if str(uses or "").startswith(CHECKOUT) and step.get("with") != CHECKOUT_WITH:
                found.append(f"{at}: the checkout's `with` is {CHECKOUT_WITH}, word for "
                             "word: main as it is, no credentials kept, the whole history")
            if str(uses or "").startswith(UPLOAD):
                uploads += 1
                if (number != len(steps) or step.get("with") != UPLOAD_WITH
                        or "if" in step or step.get("env")):
                    found.append(f"{at}: the one upload is the last step, on success alone "
                                 f"(no `if`, no `env`), with {UPLOAD_WITH}: the round records, "
                                 "nothing else")
            elif uses is not None and not str(uses).startswith(CHECKOUT):
                found.append(f"{at}: the action {uses}; the job runs a checkout, scripts and "
                             "the upload of the round records")
            if SECRETS.search(str(step.get("with") or "")):
                found.append(f"{at}: a secret handed to an action (`with`)")
            script = str(step.get("run") or "")
            if RECORDS in script:
                records += 1
                if script != RECORD_SCRIPT:
                    found.append(f"{at}: the folder of the round records is named by "
                                 "RECORD_SCRIPT alone, so that nothing else reaches the upload")
            if "run" in step and step.get("shell") != "bash":
                found.append(f"{at}: `shell: bash`, so that a pipe fails when its first "
                             "command fails")
            if EXPRESSION in script:
                found.append(f"{at}: an expression inside a `run` script; a value reaches a "
                             "script through `env`")
            for name in SCRIPTS:
                if name in script:
                    found.append(f"{at}: a script names {name}; a key is read by specfirst "
                                 "itself and never handled by a script")
            if HANDED_ON.search(script):
                found.append(f"{at}: a script writes {HANDED_ON.search(script).group(0)}, "
                             "which hands a value to every later step of the job")
            held = []
            for name, value in (step.get("env") or {}).items():
                if not SECRETS.search(str(value)):
                    continue
                if name not in SCRIPTS or value != _value(name):
                    found.append(f"{at}: `{name}: {value}`: a secret is "
                                 + " or ".join(f"`{key}: {_value(key)}`" for key in SCRIPTS))
                    continue
                held.append(name)
                if "run" not in step or uses is not None:
                    found.append(f"{at}: a key goes to a `run` step, never to an action")
                elif script not in SCRIPTS[name]:
                    found.append(f"{at}: the step that holds {name} runs one of the scripts "
                                 "of specfirst.exam.workflow.SCRIPTS and no other")
                else:
                    allowed += 1
            if len(held) > 1:
                found.append(f"{at}: holds {' and '.join(held)}; no step holds both keys")
        if uploads != 1 or records != 1:
            found.append(f"{where}: {records} steps run RECORD_SCRIPT and {uploads} upload; "
                         "one of each: the round records are the job's one artifact")
    written = len(SECRETS.findall("\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith("#"))))
    if written != allowed:
        found.append(f"`secrets` is written {written} times outside comments, and {allowed} "
                     "of them are a key in the `env` of a step of SCRIPTS")
    return found


ALLOW_TEST_ONLY = "allow_test_only"  # the keyword of GUARDED that the gate exam-2 passes
_ALLOW_WORDS = (ALLOW_TEST_ONLY, ALLOW_TEST_ONLY.replace("_", "-"))
JOB = "specfirst.exam.job"
SEALGATE = "specfirst.exam.sealgate"
# The functions that take the keyword (ADR-041, amendment of read-3d).
GUARDED = ((JOB, "write_kits"), (JOB, "refusals"), (JOB, "record_round"),
           ("specfirst.score.rounds", "make"))
# Where one hands its own keyword on to another: (module, function, the function called).
HANDED = ((JOB, "write_kits", "refusals"), (JOB, "record_round", "make"))
# The one other place that passes it: the gate's check of the refusals, in its own process.
IN_PROCESS = (SEALGATE, "refusals_check", "write_kits")


def test_only_words(command_source: str, scripts: Iterable[str]) -> list[str]:
    """Where the command line of the exam or a script of the job names the keyword
    `allow_test_only`, or an option of its name (ADR-041, the amendment of 2026-12-13): the
    gate exam-2 passes it for its throwaway seed, and nothing else may."""
    found = [f"{COMMAND}: names {word}" for word in _ALLOW_WORDS if word in command_source]
    for index, script in enumerate(scripts, start=1):
        found += [f"script {index}: names {word}" for word in _ALLOW_WORDS if word in script]
    return found


def package_sources(root: Path) -> dict[str, str]:
    """The source of every module under src/specfirst, by its path from the root."""
    return {path.relative_to(root).as_posix(): path.read_text(encoding="utf-8")
            for path in sorted((root / "src" / "specfirst").rglob("*.py"))}


def _module_of(path: str) -> str:
    parts = path.removeprefix("src/").removesuffix(".py").split("/")
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def _imported(tree: ast.AST, package: str) -> tuple[dict[str, str], list[str]]:
    """What each imported name of a module stands for, as a dotted name (its imports at any
    depth together), and the guarded modules it takes every name of (`import *`)."""
    names, stars = {}, []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for item in node.names:
                names[item.asname or item.name.split(".")[0]] = (
                    item.name if item.asname else item.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            above = package.split(".")[:len(package.split(".")) - node.level + 1]
            base = ".".join([*(above if node.level else []), *filter(None, [node.module])])
            for item in node.names:
                if item.name == "*":
                    stars += [base] if base in {module for module, _ in GUARDED} else []
                else:
                    names[item.asname or item.name] = f"{base}.{item.name}"
    return names, stars


def _dotted(node: ast.AST, names: dict[str, str]) -> str | None:
    """The dotted name an expression `a` or `a.b.c` stands for by the imports."""
    if isinstance(node, ast.Attribute):
        base = _dotted(node.value, names)
        return f"{base}.{node.attr}" if base else None
    return names.get(node.id) if isinstance(node, ast.Name) else None


def _is_constant(node: ast.AST | None, value: bool) -> bool:
    return isinstance(node, ast.Constant) and node.value is value


def _module_problems(where: str, module: str, tree: ast.Module, driver: bool = False
                     ) -> tuple[list[str], list[tuple[str, str]]]:
    """The problems of one module, and its calls that pass the keyword from outside the
    guarded functions: (the function they stand in, the function they call)."""
    package = module if where.endswith("__init__.py") else module.rpartition(".")[0]
    names, stars = _imported(tree, package)
    guarded = {f"{held}.{name}": (held, name) for held, name in GUARDED}
    own = {name: f"{module}.{name}" for held, name in GUARDED if held == module}
    names = {**names, **own}
    found = [f"{where}: takes every name of {star}" for star in stars]
    passed: list[tuple[str, str]] = []

    def at(node: ast.AST, words: str) -> None:
        found.append(f"{where}, line {getattr(node, 'lineno', 0)}: {words}")

    def look(node: ast.AST, inside: str, called: bool = False) -> None:
        if isinstance(node, ast.FunctionDef) and not inside:
            inside = node.name
            if node.name in own:
                given = {item.arg: default for item, default in
                         zip(node.args.kwonlyargs, node.args.kw_defaults, strict=True)}
                if not _is_constant(given.get(ALLOW_TEST_ONLY), False):
                    at(node, f"{node.name} does not take {ALLOW_TEST_ONLY} by keyword only, "
                             "False by default")
        target = guarded.get(_dotted(node, names) or "")
        if target and not called:
            at(node, f"{target[1]} is bound to another name or handed on, not called")
        if isinstance(node, ast.Name) and node.id == ALLOW_TEST_ONLY and not isinstance(
                node.ctx, ast.Load):
            at(node, f"{ALLOW_TEST_ONLY} is set")
        if isinstance(node, ast.Call):
            callee = guarded.get(_dotted(node.func, names) or "")
            for keyword in node.keywords:
                if keyword.arg is None and callee:
                    at(node, f"{callee[1]} is given keywords by **")
                if keyword.arg != ALLOW_TEST_ONLY:
                    continue
                if callee and (module, inside, callee[1]) in HANDED and isinstance(
                        keyword.value, ast.Name) and keyword.value.id == ALLOW_TEST_ONLY:
                    continue
                if driver and callee and _is_constant(keyword.value, True):
                    continue
                passed.append((inside, callee[1] if callee else ""))
                if driver or (module, inside, callee and callee[1]) != IN_PROCESS:
                    at(node, f"a call passes {ALLOW_TEST_ONLY}"
                       + (", not the constant True" if driver else ""))
            look(node.func, inside, called=bool(callee))
            for child in (*node.args, *node.keywords):
                look(child, inside)
            return
        if target:
            return
        for child in ast.iter_child_nodes(node):
            look(child, inside)

    look(tree, "")
    return found, passed


def test_only_problems(sources: Mapping[str, str]) -> list[str]:
    """Where a module of the package (`package_sources`) could reach the keyword
    `allow_test_only` of a function of GUARDED (ADR-041, amendment of read-3d): the gate
    exam-2 passes it for its throwaway seed and round, and nothing else may. Read by AST:
    a guarded function is only called, by an imported or a module's name, never bound to
    another name or handed on; no call passes the keyword or gives a guarded function `**`,
    but the hand-on between guarded functions (HANDED), one call of the gate's check of the
    refusals (IN_PROCESS) and the gate's driver (`sealgate.DRIVER`), which has at most one
    call of each and gives the keyword as the constant True, so no environment variable,
    file or argument the workflow could set reaches it. A function of the same name in
    another module is told apart by import. Not seen (review of read-3d, R3D-3): a function
    reached by other means than a dotted name (such as `getattr`, `vars`, `__dict__`,
    `sys.modules`, `importlib`), or by a text that is run (`exec`, `python -c`) other than
    the driver; `**`, or a binding to another name, of a function
    reached through a module bound to another name, through a module of the package that
    imported the job, or where another import takes the job's name; the keyword's name
    taken again inside a guarded function (such as by a lambda, an import, a nested function
    or class, `except ... as`)."""
    found: list[str] = []
    for path, source in sources.items():
        tree, module = ast.parse(source), _module_of(path)
        problems, passed = _module_problems(path, module, tree)
        found += problems
        if module != SEALGATE:
            continue
        if passed != [IN_PROCESS[1:]]:
            found.append(f"{path}: {len(passed)} calls pass {ALLOW_TEST_ONLY} in the gate's own "
                         f"process, one in {IN_PROCESS[1]}")
        drivers = [node.value.value for node in tree.body if isinstance(node, ast.Assign)
                   and [getattr(name, "id", None) for name in node.targets] == ["DRIVER"]
                   and isinstance(node.value, ast.Constant)]
        if len(drivers) != 1:
            found.append(f"{path}: {len(drivers)} texts named DRIVER, one with the gate's steps")
        for text in drivers:
            driver = ast.parse(text)
            found += _module_problems("the gate's driver", "", driver, driver=True)[0]
            calls = [name for node in ast.walk(driver) if isinstance(node, ast.Call)
                     and (name := _dotted(node.func, _imported(driver, "")[0]) or "") in {
                         f"{held}.{given}" for held, given in GUARDED}]
            found += [f"the gate's driver: {calls.count(name)} calls of {name}, one of each"
                      for name in sorted(set(calls)) if calls.count(name) > 1]
    return found


def check(root: Path) -> list[str]:
    path = root / PATH
    if not path.is_file():
        return [f"{PATH}: missing"]
    return problems(path.read_text(encoding="ascii"))
