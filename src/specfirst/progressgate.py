"""The checks of the progress page (gate site-1; issue #48, ADR-040).

Each check below holds one acceptance point of issue #48 and has a planted
defect that it must find (rule R5):

    twice           two builds in two processes (another hash seed, time zone,
                    locale and folder) with no network give the same bytes; a
                    third with other API answers differs
    no network      the build runs with the network cut (a network namespace of
                    its own as root, else a refusing socket); a process that
                    opens a connection under the same cut fails
    rounds          a committed round file with a kit ID stops the build, and
                    nothing is written; the issue's example round passes
    scripts off     the page without its script shows every row, its state and
                    the time of the build
    stale           the page's script, run by node, says Fresh 25 hours after the
                    build and Stale 27 hours after it
    push scan       `specfirst pushcheck folder` finds nothing in the output
    workflow        .github/workflows/pages.yml follows the rules of issue #48

`python -m specfirst.progressgate workflow` runs the workflow check alone.
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import yaml

from specfirst import progress, pushcheck, roundfiles

WORKFLOW = ".github/workflows/pages.yml"
FIXTURES = "tests/unit/progress_fixtures"
BUILT_AT = "2026-12-08T06:00:00Z"
PERMISSIONS = {"contents": "read", "pages": "write", "id-token": "write"}
_PINNED = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")
HOUR_MS = 3600 * 1000


# -- the workflow -------------------------------------------------------------------


def _steps(job: dict) -> list[dict]:
    return [s for s in job.get("steps") or [] if isinstance(s, dict)]


def workflow_problems(text: str) -> list[str]:
    """What .github/workflows/pages.yml must hold (issue #48, item 4; ADR-040)."""
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as error:
        return [f"not YAML: {error}"]
    if not isinstance(data, dict):
        return ["not a mapping"]
    found: list[str] = []
    events = data.get("on", data.get(True))  # YAML 1.1 reads the key `on` as true
    if not isinstance(events, dict) or set(events) != {"push", "schedule", "workflow_dispatch"}:
        found.append("on: push to main, schedule and workflow_dispatch, nothing else")
    else:
        if (events.get("push") or {}).get("branches") != ["main"]:
            found.append("on.push: branches [main] only")
        schedule = events.get("schedule")
        if not (isinstance(schedule, list) and len(schedule) == 1
                and isinstance(schedule[0], dict) and schedule[0].get("cron")):
            found.append("on.schedule: one daily cron")
    if data.get("permissions") != PERMISSIONS:
        found.append(f"permissions: exactly {PERMISSIONS}")
    concurrency = data.get("concurrency")
    if not (isinstance(concurrency, dict) and concurrency.get("group")
            and concurrency.get("cancel-in-progress") is False):
        found.append("concurrency: one group, a deployment under way is not cancelled")
    if "secrets." in text:
        found.append("names a secret: the page needs none")
    jobs = data.get("jobs") if isinstance(data.get("jobs"), dict) else {}
    if set(jobs) != {"build", "deploy"}:
        found.append("jobs: build and deploy")
    for name, job in jobs.items():
        for step in _steps(job if isinstance(job, dict) else {}):
            uses = step.get("uses")
            if uses is not None and not _PINNED.match(str(uses)):
                found.append(f"jobs.{name}: '{uses}' is not pinned by a full commit SHA")
    build = jobs.get("build") if isinstance(jobs.get("build"), dict) else {}
    deploy = jobs.get("deploy") if isinstance(jobs.get("deploy"), dict) else {}
    if "if" in build:
        found.append("jobs.build: has a condition; it must always run")
    if build.get("permissions") != {"contents": "read"}:
        found.append("jobs.build: permissions contents: read only")
    steps = _steps(build)
    checkout = [s for s in steps if str(s.get("uses", "")).startswith("actions/checkout@")]
    if not checkout or (checkout[0].get("with") or {}).get("fetch-depth") != 0 \
            or (checkout[0].get("with") or {}).get("persist-credentials") is not False:
        found.append("jobs.build: checkout with fetch-depth 0 and persist-credentials false")
    token = [s for s in steps if "github.token" in json.dumps(s) or "GITHUB_TOKEN" in
             json.dumps(s)]
    if len(token) != 1:
        found.append("jobs.build: exactly one step (the API step) gets the token")
    elif token[0].get("continue-on-error") is not True:
        found.append("jobs.build: the API step must not stop the build (continue-on-error)")
    order = []
    for step in steps:
        run, uses = str(step.get("run", "")), str(step.get("uses", ""))
        if "specfirst progress" in run:
            order.append("progress")
        if "pushcheck folder" in run:
            order.append("pushcheck")
        if uses.startswith("actions/upload-pages-artifact@"):
            order.append("upload")
    if order != ["progress", "pushcheck", "upload"]:
        found.append("jobs.build: the page, then its push scan, then the upload, in that "
                     f"order (found {order})")
    page_at = next((i for i, s in enumerate(steps)
                    if "specfirst progress" in str(s.get("run", ""))), None)
    if len(token) == 1 and page_at is not None and steps.index(token[0]) > page_at:
        found.append("jobs.build: the API step comes before the page")
    condition = str(deploy.get("if", ""))
    if "vars.PAGES_ENABLED" not in condition or "refs/heads/main" not in condition:
        found.append("jobs.deploy: only when the variable PAGES_ENABLED is set, on main")
    if deploy.get("needs") != "build":
        found.append("jobs.deploy: needs build")
    environment = deploy.get("environment")
    if not (isinstance(environment, dict) and environment.get("name") == "github-pages"):
        found.append("jobs.deploy: environment github-pages")
    if not any(str(s.get("uses", "")).startswith("actions/deploy-pages@")
               for s in _steps(deploy)):
        found.append("jobs.deploy: actions/deploy-pages")
    return found


PLANTED_WORKFLOWS: dict[str, Callable[[str], str]] = {
    "an action pinned by tag": lambda t: t.replace(
        "actions/deploy-pages@368f82528645a54fb793d4d04e342629a3f51346", "actions/deploy-pages@v5"),
    "a deploy job without the variable": lambda t: t.replace(
        "if: vars.PAGES_ENABLED == 'true' && github.ref == 'refs/heads/main'",
        "if: github.ref == 'refs/heads/main'"),
    "contents: write": lambda t: t.replace("permissions:\n  contents: read\n",
                                           "permissions:\n  contents: write\n", 1),
    "a build job with a condition": lambda t: t.replace(
        "  build:\n    runs-on:", "  build:\n    if: vars.PAGES_ENABLED == 'true'\n    runs-on:"),
    "an API step that stops the build": lambda t: t.replace(
        "        continue-on-error: true\n", ""),
    "no push scan of the page": lambda t: re.sub(
        r"      - name: The push scan of the page\n        run: [^\n]*\n", "", t),
}


def workflow_check(root: Path, out: Callable[[str], None]) -> bool:
    text = (root / WORKFLOW).read_text(encoding="ascii")
    found = workflow_problems(text)
    for problem in found:
        out(f"  {WORKFLOW}: {problem}")
    out(f"{WORKFLOW}: {len(found)} problems")
    ok = not found
    for name, plant in PLANTED_WORKFLOWS.items():
        planted = plant(text)
        caught = planted != text and bool(workflow_problems(planted))
        out(f"  planted: {name}: {'found' if caught else 'NOT FOUND'}")
        ok = ok and caught
    return ok


# -- builds in other processes, without network --------------------------------------


_REFUSE = (
    "import socket, sys\n"
    "def _refuse(*args, **kwargs):\n"
    "    raise OSError('the network is cut for this build')\n"
    "socket.socket.connect = _refuse\n"
    "socket.socket.connect_ex = _refuse\n"
    "socket.create_connection = _refuse\n"
    "socket.getaddrinfo = _refuse\n"
)


def cut_network(argv: list[str]) -> list[str]:
    """`argv` (a Python program) run with the network cut: in a network namespace of
    its own when this is root and `unshare` is there (git and every child too), else in
    a Python whose sockets refuse."""
    if hasattr(os, "geteuid") and os.geteuid() == 0 and shutil.which("unshare"):
        return ["unshare", "--net", "--", *argv]
    assert argv[0] == sys.executable and argv[1] == "-c"
    return [argv[0], "-c", _REFUSE + argv[2], *argv[3:]]


def run_build(root: Path, out_dir: Path, *, api: Path | None, built_at: str = BUILT_AT,
              rev: str = "HEAD", seed: str = "1", zone: str = "UTC", locale: str = "C",
              cwd: Path | None = None, network: bool = False) -> subprocess.CompletedProcess:
    """`specfirst progress` in a process of its own."""
    args = ["progress", "--out", str(out_dir), "--rev", rev, "--built-at", built_at]
    if api is not None:
        args += ["--api", str(api)]
    code = ("import sys\nfrom specfirst.cli import main\n"
            f"sys.exit(main({args!r}))\n")
    argv = [sys.executable, "-c", code]
    if not network:
        argv = cut_network(argv)
    env = {**os.environ, "SPECFIRST_ROOT": str(root), "PYTHONHASHSEED": seed, "TZ": zone,
           "LC_ALL": locale, "PYTHONDONTWRITEBYTECODE": "1"}
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-cwd-") as scratch:
        return subprocess.run(argv, cwd=cwd or scratch, env=env, capture_output=True,
                              text=True)


def network_is_cut() -> tuple[bool, str]:
    """A process that opens a connection under the same cut must fail (the plant)."""
    code = ("import socket\n"
            "socket.create_connection(('api.github.com', 443), timeout=10)\n"
            "print('connected')\n")
    done = subprocess.run(cut_network([sys.executable, "-c", code]), capture_output=True,
                          text=True)
    return done.returncode != 0 and "connected" not in done.stdout, \
        (done.stderr.strip().splitlines() or ["(no message)"])[-1]


def twice_check(root: Path, out: Callable[[str], None]) -> bool:
    api = root / FIXTURES / "api"
    cut, why = network_is_cut()
    out(f"  planted: a connection under the cut: {'refused' if cut else 'NOT REFUSED'} ({why})")
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-twice-") as scratch:
        base = Path(scratch)
        first = run_build(root, base / "one", api=api, seed="1", zone="UTC", locale="C")
        second = run_build(root, base / "two", api=api, seed="2", zone="Pacific/Auckland",
                           locale="C.UTF-8", cwd=base)
        for name, done in (("first", first), ("second", second)):
            out(f"  {name} build: exit {done.returncode}: {done.stdout.strip()}")
            if done.returncode != 0:
                out(done.stderr.strip())
                return False
        same = all((base / "one" / f).read_bytes() == (base / "two" / f).read_bytes()
                   for f in progress.OUT_FILES)
        out(f"  index.html and progress.json of the two builds: "
            f"{'the same bytes' if same else 'DIFFERENT'}")
        other_api = base / "other-api"
        shutil.copytree(api, other_api)
        with open(other_api / "pulls.jsonl", "a", encoding="ascii", newline="\n") as handle:
            handle.write('{"number": 999, "state": "open", "merged": false, '
                         '"head": "track/planted"}\n')
        third = run_build(root, base / "three", api=other_api)
        differs = third.returncode == 0 and (base / "three" / "progress.json").read_bytes() \
            != (base / "one" / "progress.json").read_bytes()
        out(f"  planted: other API answers: progress.json "
            f"{'differs' if differs else 'DOES NOT DIFFER'}")
        return cut and same and differs


# -- the round files ----------------------------------------------------------------


def example_round() -> dict:
    """The invented example of issue #47, as the fixture holds it."""
    return json.loads((Path(__file__).resolve().parents[2] / FIXTURES / "round-005.json")
                      .read_text(encoding="ascii"))


def _git(path: Path, *args: str) -> str:
    env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "planted",
           "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_NAME": "planted",
           "GIT_COMMITTER_EMAIL": "test@example.invalid",
           "GIT_AUTHOR_DATE": "2026-12-01T00:00:00+00:00",
           "GIT_COMMITTER_DATE": "2026-12-01T00:00:00+00:00"}
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(name, None)
    done = subprocess.run(["git", *args], cwd=path, env=env, capture_output=True, text=True)
    if done.returncode != 0:
        raise progress.ProgressError(f"git {' '.join(args[:2])}: {done.stderr.strip()}")
    return done.stdout


def repository_with_round(root: Path, into: Path, record: dict | None,
                          unit: str = "tfl-ae-summary") -> Path:
    """A repository of the committed files the build reads at HEAD of `root`, and one more
    commit that adds `record` as round 5 of `unit`: the build reads committed files only,
    so a planted round file must be committed to be the real case (lesson 9)."""
    into.mkdir(parents=True)
    _git(into, "init", "--quiet", "-b", "main")
    git = progress.Git(root)
    git.export("HEAD", (*progress.EXPORTED, "viewer"), into)
    for name in ("PLAN.md", "third_party/sources.yaml"):  # what makes a folder a checkout
        (into / name).parent.mkdir(parents=True, exist_ok=True)
        (into / name).write_bytes(git.run("show", f"HEAD:{name}"))
    _git(into, "add", "-A")
    _git(into, "commit", "--quiet", "-m", "the committed files the page reads")
    if record is not None:
        path = into / roundfiles.FOLDER / unit / "round-005.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="ascii")
        _git(into, "add", "-A")
        _git(into, "commit", "--quiet", "-m", "a round record")
    return into


def with_kit_id(record: dict) -> dict:
    """The plant of issue #48, acceptance 3: a round record that names a kit."""
    planted = json.loads(json.dumps(record))
    planted["kits"]["planted_note"] = "the kit sf4k7mzq"
    return planted


def rounds_check(root: Path, out: Callable[[str], None]) -> bool:
    name, _ = roundfiles.content_check()
    out(f"  the content check: {name}")
    ok = True
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-rounds-") as scratch:
        base = Path(scratch)
        honest = repository_with_round(root, base / "honest", example_round())
        done = run_build(honest, base / "honest-out", api=None, network=False)
        data = json.loads((base / "honest-out" / "progress.json").read_text(encoding="ascii")) \
            if done.returncode == 0 else {}
        row = next((r for r in data.get("rows", []) if r["unit"] == "tfl-ae-summary"), None)
        shown = row and row["train"] and row["train"]["text"]
        out(f"  the example round of #47 committed: exit {done.returncode}; tfl-ae-summary "
            f"train {shown}, state {row and row['state']}")
        ok = ok and done.returncode == 0 and shown == "98.5%"
        planted = repository_with_round(root, base / "planted", with_kit_id(example_round()))
        done = run_build(planted, base / "planted-out", api=None)
        written = [f for f in progress.OUT_FILES if (base / "planted-out" / f).exists()]
        out(f"  planted: the same round with a kit ID committed: exit {done.returncode}: "
            f"{done.stdout.strip()}; files written: {written or 'none'}")
        ok = ok and done.returncode != 0 and not written and "kit ID" in done.stdout
    return ok


# -- the page without scripts, and its freshness ------------------------------------


def static_text(page: str) -> str:
    return re.sub(r"<script>.*?</script>", "", page, flags=re.S)


def scripts_off_problems(page: str, data: dict) -> list[str]:
    """The page with its scripts removed still shows every row with its state, and the
    time of the build (issue #48, acceptance 2)."""
    static = static_text(page)
    rows = re.findall(r"<tr>(.*?)</tr>", static, flags=re.S)
    found = []
    for row in data["rows"]:
        mine = [r for r in rows if f"<code>{html.escape(row['unit'])}</code>" in r]
        if not mine:
            found.append(f"{row['unit']}: no row without scripts")
        elif f'<span class="state">{html.escape(row["state"])}</span>' not in mine[0]:
            found.append(f"{row['unit']}: its state is not shown without scripts")
    if not re.search(r'<time datetime="[0-9TZ:-]+">', static):
        found.append("the time of the build is not shown without scripts")
    if "<noscript" in static:
        found.append("a noscript block: the page must say the same with scripts on")
    return found


def scripted_rows(page: str) -> str:
    """The plant: the rows written by a script instead of standing in the page."""
    body = re.search(r"<tbody>(.*?)</tbody>", page, flags=re.S)
    assert body is not None
    moved = json.dumps(body.group(1))
    return page.replace(body.group(0), "<tbody></tbody>").replace(
        "</main>", f"<script>document.querySelector('tbody').innerHTML = {moved};</script>"
        "</main>")


def node() -> str | None:
    return shutil.which("node") or shutil.which("node.exe")


def run_freshness(page: str, hours_after: float, node_path: str) -> dict:
    """The page's script, run by node against a stand-in for the label, `hours_after`
    hours after the build; returns the label's text and class."""
    built = re.search(r'data-built-ms="([0-9]+)"', page)
    limit = re.search(r'data-stale-hours="([0-9]+)"', page)
    scripts = progress.inline_blocks(page, "script")
    if not (built and limit and scripts):
        return {"text": "", "cls": "", "error": "no label or no script"}
    now = int(built.group(1)) + int(hours_after * HOUR_MS)
    program = (
        "var attrs = {'data-built-ms': " + json.dumps(built.group(1)) + ", "
        "'data-stale-hours': " + json.dumps(limit.group(1)) + "};\n"
        "var label = {textContent: '', className: '', getAttribute: function (n) {"
        " return attrs[n]; }};\n"
        "var document = {getElementById: function (id) {"
        " return id === 'freshness' ? label : null; }};\n"
        "Date.now = function () { return " + str(now) + "; };\n"
        + "\n".join(scripts) + "\n"
        "process.stdout.write(JSON.stringify({text: label.textContent, cls: label.className}));\n")
    done = subprocess.run([node_path, "-"], input=program, capture_output=True, text=True,
                          cwd=tempfile.gettempdir(), timeout=60)
    if done.returncode != 0:
        return {"text": "", "cls": "", "error": done.stderr.strip()}
    return json.loads(done.stdout)


def stale_problems(page: str, node_path: str) -> list[str]:
    found = []
    for hours, word in ((0, "Fresh"), (25, "Fresh"), (27, "Stale"), (24 * 30, "Stale")):
        seen = run_freshness(page, hours, node_path)
        if not seen.get("text", "").startswith(word + ":"):
            found.append(f"{hours} h after the build: '{seen.get('text')}' "
                         f"{seen.get('error', '')}, not {word}")
    return found


def never_stale(page: str) -> str:
    """The plant: a script that never turns the label to stale."""
    return page.replace("var stale = age > limit * 3600000;", "var stale = false;")


# -- the gate checks ----------------------------------------------------------------


def page_check(root: Path, out: Callable[[str], None]) -> bool:
    """Scripts off, stale after 26 hours, the push scan and the leak guard, on one build
    of the checkout's HEAD; each with its plant."""
    ok = True
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-page-") as scratch:
        site = Path(scratch) / "site"
        done = run_build(root, site, api=root / FIXTURES / "api")
        out(f"  build: exit {done.returncode}: {done.stdout.strip()}")
        if done.returncode != 0:
            out(done.stderr.strip())
            return False
        page = (site / "index.html").read_text(encoding="ascii")
        data = json.loads((site / "progress.json").read_text(encoding="ascii"))

        found = scripts_off_problems(page, data)
        out(f"  scripts off: {len(data['rows'])} rows, {len(found)} problems")
        for problem in found:
            out(f"    {problem}")
        planted = scripts_off_problems(scripted_rows(page), data)
        out(f"  planted: rows written by a script: {len(planted)} problems "
            f"({'found' if planted else 'NOT FOUND'})")
        ok = ok and not found and bool(planted)

        node_path = node()
        if node_path is None:
            out("  stale: no node on this machine: the check cannot run")
            ok = False
        else:
            found = stale_problems(page, node_path)
            for hours in (25, 27):
                out(f"  {hours} h after the build: {run_freshness(page, hours, node_path)}")
            out(f"  stale after 26 hours: {len(found)} problems")
            for problem in found:
                out(f"    {problem}")
            planted = stale_problems(never_stale(page), node_path)
            out(f"  planted: a script that never says stale: {len(planted)} problems "
                f"({'found' if planted else 'NOT FOUND'})")
            ok = ok and not found and bool(planted)

        result = pushcheck.scan_folder(site, pushcheck.load_allow(root))
        out(f"  pushcheck folder: {result.files} files, {len(result.findings)} findings")
        for finding in result.findings:
            out(f"    {finding}")
        planted_site = Path(scratch) / "planted-site"
        shutil.copytree(site, planted_site)
        with open(planted_site / "index.html", "a", encoding="ascii", newline="\n") as handle:
            handle.write("<!-- someone" + "@" + "example.com -->\n")
        planted_result = pushcheck.scan_folder(planted_site, pushcheck.load_allow(root))
        out(f"  planted: an e-mail address in the page: {len(planted_result.findings)} findings")
        ok = ok and not result.findings and bool(planted_result.findings)

        leaks = progress.leak_problems(page) + progress.leak_problems(
            json.dumps(data))
        planted_leaks = progress.leak_problems(page.replace("</main>", "sf4k7mzq</main>"))
        out(f"  kit IDs on the page: {len(leaks)}; planted: {len(planted_leaks)} found")
        ok = ok and not leaks and bool(planted_leaks)
    return ok


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    from specfirst.paths import repo_root

    root = repo_root()
    checks = {"workflow": workflow_check, "twice": twice_check, "rounds": rounds_check,
              "page": page_check}
    chosen = argv or list(checks)
    unknown = [c for c in chosen if c not in checks]
    if unknown:
        print(f"progressgate: no check {', '.join(unknown)} (checks: {', '.join(checks)})")
        return 2
    ok = True
    for name in chosen:
        print(f"== {name}")
        ok = checks[name](root, print) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
