"""The shape of the exam's workflow (issue #57; docs/decisions/ADR-041.md).

`.github/workflows/exam.yml` opens a sealed seed and calls the API. `problems`
holds the file to the rules that keep both keys, the seeds and the kits from
any other job, script or artifact:

- the one trigger is `workflow_dispatch`; the workflow's permissions are
  `contents: read`, and no job widens them; one exam at a time (`concurrency`
  group `exam`, never cancelled);
- one job, on a GitHub-hosted runner, that names the protected environment
  `exam` and whose `if` is, word for word, a `workflow_dispatch` of main;
- every action is pinned by a commit SHA, and a checkout keeps no credentials;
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
  `GITHUB_OUTPUT` or `GITHUB_PATH`.

That the environment exists, has the owner as required reviewer and holds the
secrets is the owner's setting, which no file shows (docs/exam.md).
"""

from __future__ import annotations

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
ENVIRONMENT = "exam"
SEED_KEY = "SPECFIRST_SEED_KEY"
API_KEY = "ANTHROPIC_API_KEY"
CONCURRENCY = {"group": "exam", "cancel-in-progress": False}
KITS_SCRIPT = (
    '.venv/bin/python -m specfirst exam kits "$SEED" --round "$ROUND" \\\n'
    '  ${FREEZE:+--freeze "$FREEZE"} --out "$RUNNER_TEMP/kits" \\\n'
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
        steps = job.get("steps") or []
        uploads = records = 0
        for number, step in enumerate(steps, start=1):
            at = f"{where}, step {number}"
            if not isinstance(step, dict):
                found.append(f"{at}: not a step")
                continue
            uses = step.get("uses")
            if uses is not None and not PINNED.match(str(uses)):
                found.append(f"{at}: the action {uses} is not pinned by a commit SHA")
            if str(uses or "").startswith(CHECKOUT) and (
                    (step.get("with") or {}).get("persist-credentials") is not False):
                found.append(f"{at}: a checkout keeps no credentials "
                             "(`persist-credentials: false`)")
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
                if _words(script) != _words(RECORD_SCRIPT):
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
                elif _words(script) not in {_words(item) for item in SCRIPTS[name]}:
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


def check(root: Path) -> list[str]:
    path = root / PATH
    if not path.is_file():
        return [f"{PATH}: missing"]
    return problems(path.read_text(encoding="ascii"))
