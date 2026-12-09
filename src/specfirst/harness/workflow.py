"""The shape of the reader's workflow (issue #53, item 1; docs/decisions/ADR-037.md).

`.github/workflows/reader.yml` has a job that replays the kept rounds without any
secret, and a job that runs a live round with the key of the API. `problems` holds
the file to the rules that keep the key from a job a fork can start:

- the triggers are `pull_request`, `push` and `workflow_dispatch`, never
  `pull_request_target` or another event that runs with secrets on a fork's code;
- the workflow's permissions are `contents: read`, and no job widens them;
- every action is pinned by a commit SHA, and a checkout keeps no credentials;
- a secret is named in one place only: the `env` of one `run` step of a job that
  names the protected environment and whose `if` is, word for word, a
  `workflow_dispatch` of main (LIVE_IF);
- that step runs the one script LIVE_SCRIPT: the store copied into the round's cache
  (a kept answer is not paid for again, a kept round name is refused), then the round;
- what runs that script is fixed too (the second review of read-2c, G2): the step has
  the keys `name`, `env` and `run` and no other (no `shell`, no `working-directory`),
  its `env` is LIVE_ENV word for word (no `BASH_ENV` beside the key), neither its job
  nor the workflow has an `env` or `defaults`, and no action but the checkout runs
  before it in its job;
- a `run` script holds no expression: an input reaches it through `env`; no script
  names the key's variable or writes `GITHUB_ENV`, `GITHUB_OUTPUT` or `GITHUB_PATH`,
  through which a value reaches later steps;
- every job runs on a GitHub-hosted runner, never on a self-hosted one that a fork's
  pull request could reach;
- only the live job uploads an artifact, and no script names a kit folder (`--kits`):
  a workflow makes its kits from the gate seed (`--gate-kits`), whose answers may be
  public. Answers on dev or test kits are never a workflow artifact.

The rules are about the file. That the environment exists, has the owner as required
reviewer and holds the key is the owner's setting, which no file shows.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

PATH = ".github/workflows/reader.yml"
ENVIRONMENT = "reader-live"
SECRET = "ANTHROPIC_API_KEY"
TRIGGERS = ("pull_request", "push", "workflow_dispatch")
READ_ONLY = {"contents": "read"}
PINNED = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")
SECRETS = re.compile(r"\bsecrets\b")
EXPRESSION = "${{"
KEY_VALUE = "${{ secrets." + SECRET + " }}"
DISPATCH = "github.event_name == 'workflow_dispatch'"
MAIN = "github.ref == 'refs/heads/main'"
LIVE_IF = f"{DISPATCH} && {MAIN}"
LIVE_SCRIPT = (
    'cp -R src/specfirst/harness/replies "$RUNNER_TEMP/replies"\n'
    '.venv/bin/python -m specfirst run round "$ROUND" --gate-kits "$KITS" --live '
    '--cap "$CAP_USD" --conditions "$CONDITIONS" --repeats "$REPEATS" '
    '--tasks "$RUNNER_TEMP/tasks" --runs "$RUNNER_TEMP/runs" '
    '--cache "$RUNNER_TEMP/replies" --keep\n')
# The step that holds the key, whole (the second review of read-2c, G2): what runs its
# script is fixed too. Its keys, its `env` word for word (a `BASH_ENV` or another name
# beside them would run a file of an earlier step with the key), no `shell`, no
# `working-directory`; no `env` or `defaults` of its job or of the workflow, which
# would reach it; and no action before it in its job but the checkout (an action can
# write GITHUB_ENV or GITHUB_PATH, which reach every later step).
LIVE_STEP_KEYS = ("env", "name", "run")
LIVE_ENV = {SECRET: KEY_VALUE, "ROUND": "${{ inputs.round }}", "KITS": "${{ inputs.kits }}",
            "CAP_USD": "${{ inputs.cap_usd }}", "CONDITIONS": "${{ inputs.conditions }}",
            "REPEATS": "${{ inputs.repeats }}"}
UPLOAD = "actions/upload-artifact@"
CHECKOUT = "actions/checkout@"
KITS_FLAG = re.compile(r"(?<![\w-])--kits(?![\w-])")
HANDED_ON = re.compile(r"\bGITHUB_(ENV|OUTPUT|PATH)\b")
HOSTED = re.compile(r"^(ubuntu|windows|macos)-(latest|[0-9][0-9.]*)(-arm)?$")


def _words(text: str) -> str:
    """A condition or a script as its words: line continuations and blanks folded."""
    return " ".join(text.replace("\\\n", " ").split())


def _environment(job: dict) -> str | None:
    named = job.get("environment")
    if isinstance(named, dict):
        named = named.get("name")
    return str(named) if named is not None else None


def _protected(job: dict) -> bool:
    """Whether a job names the protected environment and its `if` is LIVE_IF, word for
    word: no other condition can be read for it here."""
    return _environment(job) == ENVIRONMENT and _words(str(job.get("if") or "")) == LIVE_IF


def problems(text: str) -> list[str]:
    """Why a workflow text is not the reader's workflow as the rules above want it."""
    try:
        flow = yaml.safe_load(text)
    except yaml.YAMLError as error:
        return [f"not YAML: {error}"]
    if not isinstance(flow, dict) or not isinstance(flow.get("jobs"), dict):
        return ["not a workflow: no `jobs`"]
    found = []
    triggers = flow.get("on", flow.get(True))  # YAML 1.1 reads the key `on` as true
    names = ([triggers] if isinstance(triggers, str) else list(triggers or []))
    for name in names:
        if name == "pull_request_target":
            found.append("the trigger pull_request_target runs with the secrets of the "
                         "repository on a pull request of a fork: never")
        elif name not in TRIGGERS:
            found.append(f"the trigger {name}: a reader workflow starts on "
                         + ", ".join(TRIGGERS))
    if flow.get("permissions") != READ_ONLY:
        found.append("the permissions of the workflow are `contents: read`, not "
                     f"{flow.get('permissions')!r}")
    if flow.get("env") and SECRETS.search(str(flow["env"])):
        found.append("a secret in the `env` of the workflow: every job would get it")
    for name in ("env", "defaults"):
        if name in flow:
            found.append(f"the workflow has `{name}`, which reaches the step that holds the "
                         "key: the workflow has none")
    allowed = 0
    for job_id, job in flow["jobs"].items():
        if not isinstance(job, dict):
            found.append(f"job {job_id}: not a job")
            continue
        where = f"job {job_id}"
        if "uses" in job:
            found.append(f"{where}: calls another workflow; its secrets cannot be seen here")
        if "permissions" in job and job["permissions"] != READ_ONLY:
            found.append(f"{where}: its permissions are `contents: read`, not "
                         f"{job['permissions']!r}")
        named = _environment(job)
        if named is not None and not _protected(job):
            found.append(f"{where}: names the environment {named} and is not held to a "
                         f"`workflow_dispatch` of main (`if: {LIVE_IF}`, word for word)")
        if not HOSTED.match(str(job.get("runs-on"))):
            found.append(f"{where}: runs on {job.get('runs-on')!r}; a job runs on a "
                         "GitHub-hosted runner (for example ubuntu-24.04), never a "
                         "self-hosted one")
        if SECRETS.search(str(job.get("env") or "")):
            found.append(f"{where}: a secret in the `env` of the job: every step would get it")
        holds_key = _protected(job) and any(
            isinstance(step, dict) and SECRETS.search(str(step.get("env") or ""))
            for step in job.get("steps") or [])
        if holds_key:
            found += [f"{where}: has `{name}`, which reaches the step that holds the key: the "
                      "job of the key has none"
                      for name in ("env", "defaults", "container", "services") if name in job]
        holders = 0
        before_key = True
        for number, step in enumerate(job.get("steps") or [], start=1):
            if not isinstance(step, dict):
                continue
            at = f"{where}, step {number}"
            uses = step.get("uses")
            if (holds_key and before_key and uses is not None
                    and not str(uses).startswith(CHECKOUT)
                    and not SECRETS.search(str(step.get("env") or ""))):
                found.append(f"{at}: the action {uses} runs before the step that holds the "
                             "key; an action may write GITHUB_ENV or GITHUB_PATH, which reach "
                             "it: only the checkout runs before it")
            taken = sorted(set(step.get("with") or {}) - {"persist-credentials"})
            if holds_key and before_key and str(uses or "").startswith(CHECKOUT) and taken:
                found.append(f"{at}: a checkout before the step that holds the key takes no "
                             f"input but `persist-credentials: false` (not {', '.join(taken)}): "
                             "another repository or ref would run other code with the key")
            if SECRETS.search(str(step.get("env") or "")):
                before_key = False
            if uses is not None and not PINNED.match(str(uses)):
                found.append(f"{at}: the action {uses} is not pinned by a commit SHA")
            if str(uses or "").startswith(CHECKOUT) and (
                    (step.get("with") or {}).get("persist-credentials") is not False):
                found.append(f"{at}: a checkout keeps no credentials "
                             "(`persist-credentials: false`)")
            if str(uses or "").startswith(UPLOAD) and not _protected(job):
                found.append(f"{at}: an artifact is uploaded only by the job of the "
                             f"environment {ENVIRONMENT}; answers are never an artifact of "
                             "another job")
            script = str(step.get("run") or "")
            if EXPRESSION in script:
                found.append(f"{at}: an expression inside a `run` script; a value reaches a "
                             "script through `env`")
            if KITS_FLAG.search(script):
                found.append(f"{at}: `--kits` names a kit folder; a workflow runs kits of "
                             "the gate seed only (`--gate-kits`)")
            if SECRET in script:
                found.append(f"{at}: a script names {SECRET}; the key is read by the "
                             "round itself and is never handled by a script")
            if HANDED_ON.search(script):
                found.append(f"{at}: a script writes {HANDED_ON.search(script).group(0)}, "
                             "which hands a value to every later step of the job")
            if SECRETS.search(str(step.get("with") or "")):
                found.append(f"{at}: a secret handed to an action (`with`)")
            for name, value in (step.get("env") or {}).items():
                if not SECRETS.search(str(value)):
                    continue
                if value != KEY_VALUE or name != SECRET:
                    found.append(f"{at}: `{name}: {value}`: the one secret is "
                                 f"`{SECRET}: {KEY_VALUE}`")
                elif not _protected(job):
                    found.append(f"{at}: the key in a job that is not the job of the "
                                 f"environment {ENVIRONMENT} on a `workflow_dispatch` of main")
                elif "run" not in step or uses is not None:
                    found.append(f"{at}: the key goes to a `run` step, never to an action")
                elif _words(script) != _words(LIVE_SCRIPT):
                    found.append(f"{at}: the step that holds the key runs this script and "
                                 f"no other: {_words(LIVE_SCRIPT)}")
                elif sorted(step) != sorted(LIVE_STEP_KEYS):
                    found.append(f"{at}: the step that holds the key has the keys "
                                 f"{', '.join(LIVE_STEP_KEYS)} and no other (not "
                                 f"{', '.join(sorted(set(step) - set(LIVE_STEP_KEYS)))}): "
                                 "a `shell` or a `working-directory` changes what runs its "
                                 "script")
                elif step.get("env") != LIVE_ENV:
                    found.append(f"{at}: the `env` of the step that holds the key is "
                                 + ", ".join(f"{key}: {value}" for key, value in
                                             LIVE_ENV.items())
                                 + ", word for word, and no other name (a `BASH_ENV` runs a "
                                 "file of an earlier step with the key)")
                else:
                    allowed += 1
                    holders += 1
        if holders > 1:
            found.append(f"{where}: {holders} steps hold the key; one does")
    written = len(SECRETS.findall("\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith("#"))))
    if written != allowed:
        found.append(f"`secrets` is written {written} times outside comments, and "
                     f"{allowed} of them are the key in the `env` of the live step")
    return found


def check(root: Path) -> list[str]:
    """The problems of the reader's workflow of a checkout."""
    path = root / PATH
    if not path.is_file():
        return [f"{PATH}: missing"]
    return problems(path.read_text(encoding="ascii"))
