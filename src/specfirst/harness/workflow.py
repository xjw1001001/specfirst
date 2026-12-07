"""The shape of the reader's workflow (issue #53, item 1; docs/decisions/ADR-037.md).

`.github/workflows/reader.yml` has a job that replays the kept rounds without any
secret, and a job that runs a live round with the key of the API. `problems` holds
the file to the rules that keep the key from a job a fork can start:

- the triggers are `pull_request`, `push` and `workflow_dispatch`, never
  `pull_request_target` or another event that runs with secrets on a fork's code;
- the workflow's permissions are `contents: read`, and no job widens them;
- every action is pinned by a commit SHA, and a checkout keeps no credentials;
- a secret is named in one place only: the `env` of one `run` step of a job that
  names the protected environment and runs only on a `workflow_dispatch` of main;
- a `run` script holds no expression: an input reaches it through `env`;
- only that job uploads an artifact, and no script names a kit folder (`--kits`):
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
UPLOAD = "actions/upload-artifact@"
CHECKOUT = "actions/checkout@"
KITS_FLAG = re.compile(r"(?<![\w-])--kits(?![\w-])")


def _environment(job: dict) -> str | None:
    named = job.get("environment")
    if isinstance(named, dict):
        named = named.get("name")
    return str(named) if named is not None else None


def _protected(job: dict) -> bool:
    """Whether a job names the protected environment and runs only on a dispatch of main."""
    condition = str(job.get("if") or "")
    return (_environment(job) == ENVIRONMENT and DISPATCH in condition and MAIN in condition
            and "||" not in condition)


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
                         f"`workflow_dispatch` of main (`if: {DISPATCH} && {MAIN}`)")
        if SECRETS.search(str(job.get("env") or "")):
            found.append(f"{where}: a secret in the `env` of the job: every step would get it")
        holders = 0
        for number, step in enumerate(job.get("steps") or [], start=1):
            if not isinstance(step, dict):
                continue
            at = f"{where}, step {number}"
            uses = step.get("uses")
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
