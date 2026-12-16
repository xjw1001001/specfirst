"""The checks of the progress page (gates site-1 and site-2; issue #48, ADR-040).

Each check below holds one acceptance point of issue #48 and has a planted
defect that it must find (rule R5):

    twice           two builds in two processes (another hash seed, time zone,
                    locale and folder) with no network give the same bytes; a
                    third with other API answers differs (compared when the
                    three read the same branch tips, else built again)
    no network      the build runs with the network cut (a network namespace of
                    its own as root, else a refusing socket); a process that
                    opens a connection under the same cut fails
    unreadable      a track branch whose standard cannot be read gives the same
                    bytes in two processes, and names no folder of the build
    rounds          a committed round file with a kit ID stops the build, and
                    nothing is written; a valid round@0 record passes, with a
                    README beside the records
    scripts off     the page without its script shows every row, its state and
                    the time of the build
    stale           the page's one script is the one pinned beside its rule
                    (progress.SCRIPT_SHA256), its label holds the build time and
                    the limit of 26 hours, and
                    the rule (progress.freshness, the script's arithmetic) says
                    Fresh at 26 hours and Stale one second later. WSL has no
                    node: pages.yml runs the script itself under node
                    (`python -m specfirst.progressgate stale PAGE`)
    push scan       `specfirst pushcheck folder` finds nothing in the output
    workflow        .github/workflows/pages.yml follows the rules of issue #48

The page of the amendment of site-2 (ADR-040), on the checkout's page and on a
page with scored rounds (`scored_repository`):

    no-JS reading   with the script removed every row is shown, none hidden, with
                    its state, scores, gap and hash; the time of the build, the
                    freshness rule and the Overall numbers stand as text; the
                    filter bar is hidden and each control labelled
    card layout     under 43.75rem each row is a card: the narrow rule, a
                    data-label on each cell equal to its column, the unit on top,
                    no fixed width beyond a phone
    contrast        each pair of colour tokens at its minimum (WCAG 2 AA) in the
                    light and the dark theme, the bar's classes ordered strict
                    first, no colour outside the tokens

`python -m specfirst.progressgate CHECK...` runs the checks named (workflow,
twice, rounds, page, nojs, cards, contrast); `... demo OUT [BUILT_AT]` builds
the scored page into OUT.
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

import yaml

from specfirst import progress, pushcheck, roundfiles

WORKFLOW = ".github/workflows/pages.yml"
FIXTURES = "tests/unit/progress_fixtures"
BUILT_AT = "2026-12-08T06:00:00Z"
PERMISSIONS = {"contents": "read", "pages": "write", "id-token": "write"}
_PINNED = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")
HOUR_MS = progress.HOUR_MS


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
        if "progressgate stale" in run:
            order.append("stale")
        if "pushcheck folder" in run:
            order.append("pushcheck")
        if uses.startswith("actions/upload-pages-artifact@"):
            order.append("upload")
    if order != ["progress", "stale", "pushcheck", "upload"]:
        found.append("jobs.build: the page, the stale rule by node, the push scan, then the "
                     f"upload, in that order (found {order})")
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
    "no stale rule by node": lambda t: re.sub(
        r"      - name: The stale rule of the page, by node\n        run: [^\n]*\n", "", t),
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


def _tips(folder: Path) -> list:
    return json.loads((folder / "progress.json").read_text(encoding="ascii"))[
        "inputs"]["branches"]


ATTEMPTS = 3  # builds of the live checkout, while other sessions' pushes move its branch refs


def twice_check(root: Path, out: Callable[[str], None]) -> bool:
    """Two builds of the checkout in two processes give the same bytes; a third with other
    API answers gives another progress.json. The checkout's refs/remotes/origin/track/* move
    when another session pushes and this one fetches: the builds are compared only when they
    read the same branch tips, else built again, up to ATTEMPTS times (review of site-1,
    pass 2, P2-2). A difference with the same tips fails."""
    api = root / FIXTURES / "api"
    cut, why = network_is_cut()
    out(f"  planted: a connection under the cut: {'refused' if cut else 'NOT REFUSED'} ({why})")
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-twice-") as scratch:
        base = Path(scratch)
        other_api = base / "other-api"
        shutil.copytree(api, other_api)
        with open(other_api / "pulls.jsonl", "a", encoding="ascii", newline="\n") as handle:
            handle.write('{"number": 999, "state": "open", "merged": false, '
                         '"head": "track/planted"}\n')
        for attempt in range(1, ATTEMPTS + 1):
            for name in ("one", "two", "three"):
                shutil.rmtree(base / name, ignore_errors=True)
            builds = {
                "first": run_build(root, base / "one", api=api, seed="1", zone="UTC",
                                   locale="C"),
                "second": run_build(root, base / "two", api=api, seed="2",
                                    zone="Pacific/Auckland", locale="C.UTF-8", cwd=base),
                "third, other API answers": run_build(root, base / "three", api=other_api)}
            for name, done in builds.items():
                out(f"  {name} build: exit {done.returncode}: {done.stdout.strip()}")
                if done.returncode != 0:
                    out(done.stderr.strip())
                    return False
            if _tips(base / "one") == _tips(base / "two") == _tips(base / "three"):
                break
            out(f"  attempt {attempt}: the branch tips moved between the builds (a fetch "
                "after another session's push); built again")
        else:
            out(f"  the branch tips moved in each of {ATTEMPTS} attempts: not compared")
            return False
        same = all((base / "one" / f).read_bytes() == (base / "two" / f).read_bytes()
                   for f in progress.OUT_FILES)
        out(f"  index.html and progress.json of the two builds: "
            f"{'the same bytes' if same else 'DIFFERENT'}")
        differs = (base / "three" / "progress.json").read_bytes() \
            != (base / "one" / "progress.json").read_bytes()
        out(f"  planted: other API answers: progress.json "
            f"{'differs' if differs else 'DOES NOT DIFFER'}")
        return cut and same and differs and unreadable_check(root, base, out)


def with_unreadable_branch(repository: Path, name: str = "unreadable") -> str:
    """A remote-tracking branch track/<name>, not merged, whose standard has no
    versions.yaml: a standard this code cannot read (review of site-1, pass 1, finding 1)."""
    _git(repository, "checkout", "--quiet", "-b", name)
    (repository / "standard" / "versions.yaml").unlink()
    _git(repository, "commit", "--quiet", "-am", "a standard without versions.yaml")
    commit = _git(repository, "rev-parse", "HEAD").strip()
    _git(repository, "checkout", "--quiet", "main")
    _git(repository, "update-ref", f"refs/remotes/origin/track/{name}", commit)
    _git(repository, "branch", "--quiet", "-D", name)
    return f"track/{name}"


def unreadable_check(root: Path, base: Path, out: Callable[[str], None]) -> bool:
    """Two builds in two processes of a repository with a branch whose standard cannot be
    read: the same bytes, the branch's problem named, no folder of the build in it."""
    repository = repository_with_rounds(root, base / "unreadable", [])
    branch = with_unreadable_branch(repository)
    builds = [run_build(repository, base / "unreadable-one", api=None, seed="1"),
              run_build(repository, base / "unreadable-two", api=None, seed="2",
                        zone="Pacific/Auckland", cwd=base)]
    if any(done.returncode for done in builds):
        out(f"  a branch whose standard cannot be read: the build fails: "
            f"{[done.stdout.strip() for done in builds]}")
        return False
    texts = [(base / folder / "progress.json").read_text(encoding="ascii")
             for folder in ("unreadable-one", "unreadable-two")]
    problem = next((b.get("problem") for b in json.loads(texts[0])["inputs"]["branches"]
                    if b["name"] == branch), None)
    leaked = [text for text in texts if "specfirst-progress-" in text
              or tempfile.gettempdir() in text]
    out(f"  {branch}, a standard that cannot be read: problem {problem!r}; two builds: "
        f"{'the same bytes' if texts[0] == texts[1] else 'DIFFERENT'}; a folder of the "
        f"build named: {'YES' if leaked else 'no'}")
    return bool(problem) and texts[0] == texts[1] and not leaked


# -- the round files ----------------------------------------------------------------


ROUND_FIXTURES = FIXTURES + "/rounds"


def example_round(name: str = "dev-table-family") -> dict:
    """A valid record of the round session's examples (tests/unit/progress_fixtures/
    rounds/README.md): by default `tfl-ae-summary`, round 1, dev, 310 of 400 (77.5%)."""
    path = Path(__file__).resolve().parents[2] / ROUND_FIXTURES / f"{name}.json"
    return json.loads(path.read_text(encoding="ascii"))


def round_text(record: dict) -> str:
    """The canonical text of a round file (`specfirst.score.rounds.text_of`)."""
    return json.dumps(record, indent=1, sort_keys=True, ensure_ascii=True) + "\n"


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


def repository_with_rounds(root: Path, into: Path, records: list[dict],
                           note: bool = False) -> Path:
    """A repository of the committed files the build reads at HEAD of `root`, without the
    round records of HEAD, and one more commit that adds each record as
    `docs/rounds/<unit>/round-<NNN>.json` by its own unit and round (and, with `note`, a
    README beside them): the build reads committed files only, so a planted round file
    must be committed to be the real case (lesson 9). It holds the records given and no
    others: HEAD's own (from read-3b, round 1 of the slice) would add rows and take the
    place of a planted record of the same unit and round."""
    into.mkdir(parents=True)
    _git(into, "init", "--quiet", "-b", "main")
    git = progress.Git(root)
    git.export("HEAD", (*progress.EXPORTED, "viewer"), into)
    _drop_round_records(into)
    for name in ("PLAN.md", "third_party/sources.yaml"):  # what makes a folder a checkout
        (into / name).parent.mkdir(parents=True, exist_ok=True)
        (into / name).write_bytes(git.run("show", f"HEAD:{name}"))
    _git(into, "add", "-A")
    _git(into, "commit", "--quiet", "-m", "the committed files the page reads")
    if records or note:
        folder = into / roundfiles.FOLDER
        for record in records:
            path = folder / str(record["unit"]) / f"round-{int(record['round']):03d}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(round_text(record), encoding="ascii", newline="\n")
        if note:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "README.md").write_text("# Round records\n\nNot a record.\n",
                                              encoding="ascii", newline="\n")
        _git(into, "add", "-A")
        _git(into, "commit", "--quiet", "-m", "round records")
    return into


def _drop_round_records(into: Path) -> None:
    """Every round record exported into `into` (`docs/rounds/<unit>/round-<NNN>.json`)
    removed, and a unit's folder left empty by it; the notes beside them stay."""
    folder = into / roundfiles.FOLDER
    if not folder.is_dir():
        return
    for unit in sorted(path for path in folder.iterdir() if path.is_dir()):
        for path in sorted(unit.iterdir()):
            if path.is_file() and roundfiles.FILE.match(path.name):
                path.unlink()
        if not any(unit.iterdir()):
            unit.rmdir()


def current_hashes(repository: Path, unit: str) -> dict:
    """The hashes of `unit`, `core` and `machine` at HEAD of a repository, as the page
    computes them, for a record on current code."""
    from specfirst.harness import units as harness_units

    tree = progress.read_tree(repository)
    assert tree.default is not None, tree.details
    return {"unit": harness_units.unit_hash(repository, unit, *tree.default),
            **{name: harness_units.shared_hash(repository, name)
               for name in harness_units.SHARED}}


def with_kit_id(record: dict) -> dict:
    """The plant of issue #48, acceptance 3: a sealed round whose freeze tag is a kit ID.
    The schema allows a freeze tag of that form, and the round session's check of a
    committed record knows no kit; the kit-ID check of specfirst.roundfiles refuses it."""
    planted = json.loads(json.dumps(record))
    planted["conditions"]["split"] = "sealed"
    planted["conditions"]["freeze"] = "sf4k7mzq"
    planted["kits"]["by_split"] = {"sealed": planted["kits"]["count"]}
    return planted


def rounds_check(root: Path, out: Callable[[str], None]) -> bool:
    name, _ = roundfiles.content_check()
    out(f"  the content check: {name}")
    ok = True
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-rounds-") as scratch:
        base = Path(scratch)
        honest = repository_with_rounds(root, base / "honest", [example_round()], note=True)
        done = run_build(honest, base / "honest-out", api=None, network=False)
        data = json.loads((base / "honest-out" / "progress.json").read_text(encoding="ascii")) \
            if done.returncode == 0 else {}
        row = next((r for r in data.get("rows", []) if r["unit"] == "tfl-ae-summary"), None)
        shown = row and row["train"] and row["train"]["text"]
        out(f"  the dev example of round@0 committed, with a README beside it: exit "
            f"{done.returncode}; tfl-ae-summary train {shown}, state {row and row['state']}, "
            f"records read {data.get('rounds')}")
        ok = ok and done.returncode == 0 and shown == "77.5%" and data.get("rounds") == 1
        planted = repository_with_rounds(root, base / "planted",
                                         [with_kit_id(example_round())])
        done = run_build(planted, base / "planted-out", api=None)
        written = [f for f in progress.OUT_FILES if (base / "planted-out" / f).exists()]
        out(f"  planted: a sealed round with a kit ID as its freeze tag, committed: exit "
            f"{done.returncode}: {done.stdout.strip()}; files written: {written or 'none'}")
        ok = ok and done.returncode != 0 and not written and "kit ID" in done.stdout \
            and "sf4k7mzq" not in done.stdout
    return ok


# -- the page without scripts, and its freshness ------------------------------------


def static_text(page: str) -> str:
    return re.sub(r"<script>.*?</script>", "", page, flags=re.S)


def body_rows(page: str) -> list[str]:
    """The rows of the table's body, each from its `<tr ...>` to its `</tr>`."""
    body = re.search(r"<tbody\b[^>]*>(.*?)</tbody>", page, flags=re.S)
    return re.findall(r"<tr\b[^>]*>.*?</tr>", body.group(1), flags=re.S) if body else []


def row_of(rows: list[str], unit: str) -> str | None:
    head = re.compile(r'<th scope="row"[^>]*><code>' + re.escape(html.escape(unit))
                      + "</code>")
    mine = [r for r in rows if head.search(r)]
    return mine[0] if mine else None


def plain(text: str) -> str:
    """The text of markup, as a reader sees it: tags dropped, references resolved."""
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())


def scripts_off_problems(page: str, data: dict) -> list[str]:
    """The page with its scripts removed still shows every row with its state, and the
    time of the build (issue #48, acceptance 2)."""
    static = static_text(page)
    rows = body_rows(static)
    found = []
    for row in data["rows"]:
        mine = row_of(rows, row["unit"])
        if mine is None:
            found.append(f"{row['unit']}: no row without scripts")
        elif not re.search(r'<span class="pill [^"]*">' + re.escape(html.escape(row["state"]))
                           + "</span>", mine):
            found.append(f"{row['unit']}: its state is not shown without scripts")
    if not re.search(r'<time datetime="[0-9TZ:-]+">', static):
        found.append("the time of the build is not shown without scripts")
    if "<noscript" in static:
        found.append("a noscript block: the page must say the same with scripts on")
    return found


def scripted_rows(page: str) -> str:
    """The plant: the rows written by a script instead of standing in the page."""
    body = re.search(r"<tbody\b[^>]*>(.*?)</tbody>", page, flags=re.S)
    assert body is not None
    moved = json.dumps(body.group(1))
    return page.replace(body.group(0), "<tbody></tbody>").replace(
        "</main>", f"<script>document.querySelector('tbody').innerHTML = {moved};</script>"
        "</main>")


# -- the page of site-2: the reading without scripts, the cards, the colours ---------
#
# ADR-040, amendment of site-2. The checks read the markup and the stylesheet; no browser
# renders the page here (WSL has none). The screenshots of the report show the rendering.


MINUS, UP, DOWN = chr(0x2212), chr(0x25B2), chr(0x25BC)  # as the page shows them


def _scored_cells(row: dict) -> list[str]:
    """What a row must show of its scores, gap and hash, as progress.json holds them: each
    score with its change or 'first', its split when dev or sealed and 'older code' when
    its hash is not current; the gap with its sign, its arrow and its words."""
    shown = []
    for column in ("train", "test"):
        score = row[column]
        if not score:
            continue
        if score["text"] is None:
            shown.append(f"round {score['round']:03d}: no score")
            continue
        shown.append(score["text"])
        change = score.get("change")
        shown.append(f"{change['points']} pts" if change else "first")
        if score.get("split") in ("dev", "sealed"):
            shown.append(score["split"])
        if not score.get("current"):
            shown.append("older code")
    gap = row["train_minus_test"]
    if gap and gap["points"] is None:
        shown.append("not comparable")
    elif gap:
        points = gap["points"]
        size = points.lstrip("-")
        if points.strip("0.-") == "":
            shown += [f"{points} =", "train equal to test"]
        elif points.startswith("-"):
            shown += [f"{MINUS}{size} {DOWN}", f"train {size} points lower than test"]
        else:
            shown += [f"+{size} {UP}", f"train {size} points higher than test"]
    if row["hash"]:
        shown.append(row["hash"][:12])
    return shown


# The rules of the stylesheet that may hide something: an element marked hidden (the
# filter bar without its script); what a wide screen hides (the table's copy of the state,
# the folds); what a phone hides (the State cell, whose copy stands on a card's first
# line, the open items' line break, a cell with nothing to show, the wide blocks that
# folds hold and the note markers). The card check holds that each is hidden on its side
# only and that each fold holds its block. Any other rule that hides (display none,
# visibility hidden, opacity 0) could hide rows or values until a script shows them.
WIDE_HIDES = (".units th .m", ".fold")
PHONE_HIDES = (".units td.c-state", ".units td.c-open br", ".units td.empty", ".wide", ".nm")
MAY_HIDE = ("[hidden]", *WIDE_HIDES, *PHONE_HIDES)
_HIDES = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0(?:[;\s]|$)")
# The rules that may clip a box to nothing: text for screen readers only, the header row
# of the cards and the column names a card hides from sight.
MAY_CLIP = (".vh", ".units thead", ".units td.c-open::before", ".units td.c-meta::before")
_VOID = frozenset(("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
                   "source", "track", "wbr"))


def open_elements(markup: str, at: int) -> list[str]:
    """The start tags of the elements open at offset `at` of the markup, outermost first."""
    stack: list[tuple[str, str]] = []
    for tag in re.finditer(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>", markup[:at]):
        name = tag.group(2).lower()
        if tag.group(1):
            while stack and stack.pop()[0] != name:
                pass
        elif name not in _VOID and not tag.group(0).endswith("/>"):
            stack.append((name, tag.group(0)))
    return [t for _, t in stack]


def overall_totals(data: dict) -> dict:
    """The outputs in gold and the cells right of all over the rows of overall_counts."""
    found = {}
    for column in ("train", "test"):
        scores = [r[column] for r in data["rows"] if r[column]
                  and r[column].get("outputs") and r[column]["outputs"]["gold"]]
        found[column] = {"gold": sum(s["outputs"]["gold"] for s in scores),
                         "right": sum(s["cells"]["right"] for s in scores),
                         "cells": sum(s["cells"]["of"] for s in scores)}
    return found


def overall_counts(data: dict) -> dict:
    """The four classes of each column, summed from progress.json here, not by the page's
    own code: what the Overall block must print."""
    found = {}
    for column in ("train", "test"):
        outputs = [r[column]["outputs"] for r in data["rows"] if r[column]
                   and r[column].get("outputs") and r[column]["outputs"]["gold"]]
        found[column] = {
            "strict": sum(o["strict"] for o in outputs),
            "lenient": sum(o["lenient"] - o["strict"] for o in outputs),
            "produced": sum(o["produced"] - o["lenient"] for o in outputs),
            "not produced": sum(o["gold"] - o["produced"] for o in outputs),
        } if outputs else None
    return found


def nojs_problems(page: str, data: dict, built_at: str = BUILT_AT) -> list[str]:
    """The page read with its script removed (ADR-040, amendment of site-2): every row shown
    and none hidden, each with its state, scores, gap and hash; the time of the build; the
    freshness rule; the Overall numbers as text; the filter bar hidden, since its controls
    need the script; each control labelled."""
    static = static_text(page)
    found = scripts_off_problems(page, data)
    rows = body_rows(static)
    for row in data["rows"]:
        mine = row_of(rows, row["unit"])
        if mine is None:
            continue
        tag = re.match(r"<tr\b[^>]*>", mine)
        if tag and re.search(r"\shidden\b", tag.group(0)):
            found.append(f"{row['unit']}: the row is hidden without scripts")
        text = plain(mine)
        found += [f"{row['unit']}: '{want}' is not in its row without scripts"
                  for want in _scored_cells(row) if want not in text]
        if row["hash"] and f'title="{row["hash"]}"' not in mine:
            found.append(f"{row['unit']}: the whole unit hash is not in its title")
    units = re.search(r'aria-labelledby="h-units".*?</tbody>', static, flags=re.S)
    for tag in re.findall(r"<[a-z]+\b[^>]*\shidden\b[^>]*>", units.group(0) if units else ""):
        if 'id="filters"' not in tag and not tag.startswith("<tr"):
            found.append(f"the table or its box is hidden without scripts: {tag[:50]}")
    if units is None:
        found.append("no section of the units' table")
    else:
        for tag in re.findall(r'<([a-z]+)\b[^>]*\bclass="(?:[^"]*\s)?vh[\s"]', units.group(0)):
            if tag not in ("span", "caption"):
                found.append(f"a <{tag}> of the table clipped to nothing (class vh)")
        for tag in re.findall(r'<([a-z]+)\b[^>]*\saria-hidden="true"', units.group(0)):
            if tag != "span":
                found.append(f"a <{tag}> of the table hidden from screen readers")
    # Every element around the table: none hidden, none a closed details element.
    bare = re.sub(r"<!--.*?-->", "", static, flags=re.S)
    table = bare.find('<table id="units"')
    for tag in open_elements(bare, table) if table >= 0 else []:
        if re.search(r'\shidden\b|\saria-hidden="true"', tag) or (
                re.match(r"<(?:details|dialog)\b", tag) and not re.search(r"\sopen\b", tag)):
            found.append(f"the table is inside an element hidden or closed: {tag[:50]}")
    for selector, body in css_rules("\n".join(progress.inline_blocks(page, "style"))):
        if _HIDES.search(body):
            found += [f"a rule of the stylesheet hides '{part.strip()}'"
                      for part in selector.split(",") if part.strip() not in MAY_HIDE]
        if re.search(r"(?<![a-z-])clip(?:-path)?\s*:(?!\s*(?:none|auto)\b)", body):
            found += [f"a rule of the stylesheet clips '{part.strip()}' to nothing"
                      for part in selector.split(",") if part.strip() not in MAY_CLIP]
    if f'<time datetime="{built_at}">' not in static:
        found.append("the time of the build is not shown without scripts")
    pill = re.search(r'<span id="freshness"[^>]*>(.*?)</span>', static, flags=re.S)
    if not pill or f"{progress.STALE_HOURS} hours" not in plain(pill.group(1)):
        found.append("the freshness pill does not give the rule without scripts")
    block = re.search(r'id="h-overall".*?</section>', static, flags=re.S)
    shown = plain(block.group(0)) if block else ""
    counts = overall_counts(data)
    if not any(counts.values()):
        if "Nothing is scored yet" not in shown:
            found.append("Overall: nothing is scored, and the block does not say so")
    titles = dict(progress.SPLITS_SHOWN)
    for column, classes in counts.items():
        totals = overall_totals(data)[column]
        if not totals["gold"]:
            continue
        # Each column's numbers under its own heading, as text.
        part = re.search(r'<div class="split"><h3>' + re.escape(titles[column])
                         + r' .*?(?=<div class="split">|$)', block.group(0) if block else "",
                         flags=re.S)
        mine = plain(part.group(0)) if part else ""
        for name, count in (classes or {}).items():
            share = progress.percent_text(Fraction(count, totals["gold"]))
            if not re.search(rf"(?<!not )(?<![a-z]){re.escape(name)} {count} "
                             rf"\({re.escape(share)}\)", mine):
                found.append(f"Overall, {titles[column]}: '{name} {count} ({share})' is not "
                             "printed under it")
        share = progress.percent_text(Fraction(totals["right"], totals["cells"])) \
            if totals["cells"] else "-"
        right = (f"Of {totals['gold']} outputs in gold. Cells right: {totals['right']} of "
                 f"{totals['cells']} ({share}).")
        if right not in mine:
            found.append(f"Overall, {titles[column]}: '{right}' is not printed under it")
    bar = re.search(r'<div\b[^>]*\bid="filters"[^>]*>', static)
    if bar is None:
        found.append("no filter bar")
    elif not re.search(r"\shidden\b", bar.group(0)):
        found.append("the filter bar is shown without scripts, where its controls do nothing")
    labelled = set(re.findall(r'<label for="([^"]+)"', static))
    for control in re.findall(r"<(?:select|input|textarea)\b[^>]*>", static):
        named = re.search(r'\bid="([^"]+)"', control)
        if not named or named.group(1) not in labelled:
            found.append(f"a control without a label: {control[:40]}")
    return found


def hidden_row(page: str) -> str:
    """The plant: a row hidden until the script shows it."""
    return re.sub(r"<tr\b(?=[^>]*data-kind=)", "<tr hidden", page, count=1)


def scripted_score(page: str) -> str:
    """The plant: the first score left empty for the script to write."""
    return re.sub(r'<span class="v">[^<]*</span>', '<span class="v"></span>', page, count=1)


def shown_filters(page: str) -> str:
    """The plant: the filter bar shown without the script."""
    return page.replace(' aria-label="Filter the rows" hidden>', ' aria-label="Filter the rows">',
                        1)


def hidden_table(page: str) -> str:
    """The plant: the rows' group hidden until a script shows it."""
    return page.replace('<tbody role="rowgroup">', '<tbody role="rowgroup" hidden>', 1)


def rows_hidden_by_style(page: str) -> str:
    """The plant: a rule of the stylesheet that hides the rows."""
    return page.replace("</style>", ".units tbody tr { display: none; }\n</style>", 1)


def section_hidden(page: str) -> str:
    """The plant: the units' section hidden until a script shows it."""
    return page.replace('<section class="card flush" aria-labelledby="h-units">',
                        '<section class="card flush" aria-labelledby="h-units" hidden>', 1)


def section_unread(page: str) -> str:
    """The plant: the units' section hidden from screen readers."""
    return page.replace('<section class="card flush" aria-labelledby="h-units">',
                        '<section class="card flush" aria-labelledby="h-units" '
                        'aria-hidden="true">', 1)


def table_folded(page: str) -> str:
    """The plant: the table's box inside a closed details element."""
    return page.replace('<div class="tablebox">',
                        '<details><summary>Units</summary><div class="tablebox">', 1).replace(
        "</table></div>", "</table></div></details>", 1)


def rows_hidden_tightly(page: str) -> str:
    """The plant: a rule that hides the rows, written without spaces."""
    return page.replace("</style>", ".units tbody{display:none}\n</style>", 1)


def rows_clipped(page: str) -> str:
    """The plant: the rows' group clipped to nothing by the class for screen readers."""
    return page.replace('<tbody role="rowgroup">', '<tbody role="rowgroup" class="vh">', 1)


def gap_reversed(page: str) -> str:
    """The plant: the gap printed with the other sign, arrow and words."""
    return page.replace("+2.0 &#9650;", "&#8722;2.0 &#9660;", 1).replace(
        "points higher than test", "points lower than test", 1)


def split_left_out(page: str) -> str:
    """The plant: a sealed score whose split is not named."""
    return page.replace(", sealed</span>", "</span>", 1)


def overall_swapped(page: str) -> str:
    """The plant: the Overall's two columns under each other's headings."""
    return page.replace('<h3>Train or dev ', '<h3>@ ', 1).replace(
        '<h3>Test ', '<h3>Train or dev ', 1).replace('<h3>@ ', '<h3>Test ', 1)


def unlabelled_control(page: str) -> str:
    """The plant: a control whose label is gone."""
    return re.sub(r'<label for="f-kind">[^<]*</label>', "", page, count=1)


NARROW = "@media (max-width: 43.75rem)"
PHONE_REM = 20  # a fixed width beyond this (320 px) does not fit the narrowest phone


def css_block(css: str, prelude: str) -> str | None:
    """The text inside the braces of the first block that starts with `prelude`."""
    start = css.find(prelude)
    if start < 0:
        return None
    opened = css.find("{", start)
    depth = 0
    for at in range(opened, len(css)):
        depth += {"{": 1, "}": -1}.get(css[at], 0)
        if depth == 0:
            return css[opened + 1:at]
    return None


def without_blocks(css: str, preludes: tuple[str, ...]) -> str:
    """The stylesheet without the blocks that start with one of `preludes`."""
    for prelude in preludes:
        while (inner := css_block(css, prelude)) is not None:
            start = css.find(prelude)
            end = css.find("{", start) + 1 + len(inner) + 1
            css = css[:start] + css[end:]
    return css


def css_rules(css: str) -> list[tuple[str, str]]:
    """(selector, declarations) of the plain rules of a block, whitespace made single."""
    return [(" ".join(s.split()), " ".join(b.split()))
            for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", css)]


def _rule(rules: list[tuple[str, str]], selector: str, *declarations: str) -> bool:
    return any(selector in s and all(d in b for d in declarations) for s, b in rules)


# The compact card (ADR-040, amendment of site-2): each rule of the narrow block that
# makes it, as (selector, declarations, what it does). The lines of a card are flex lines:
# the unit, its kind and its state, then the title (order 1); the scores and the gap
# (order 2); a break; the open items, branches and confirmed defaults (order 4); a break;
# a muted last line (order 6 for the newest round, 7 for the rest). A cell with nothing
# to show is left out.
CARD_RULES = (
    (".units tbody tr", ("display: flex", "flex-wrap: wrap"),
     "rows as cards whose cells fall into lines"),
    (".units thead", ("position: absolute", "clip-path: inset(50%)"),
     "the header row hidden from sight, kept for screen readers"),
    (".units td::before", ("content: attr(data-label)",), "each value with its column's name"),
    (".units tbody th", ("order: 1", "flex-basis: 100%"), "the unit on top, on its own lines"),
    (".units th .m", ("display: inline-flex",), "the state on the first line"),
    (".units td.c-state", ("display: none",), "the State cell giving way to the first line"),
    (".units td.c-score", ("order: 2", "flex: 1 1 0"), "Train and Test side by side"),
    (".units td.c-gap", ("order: 2", "flex: 1 1 0"), "the gap beside the scores"),
    (".units td.c-gap::before", ("display: block",),
     "the gap's name above its value, so it fits a third of a narrow card"),
    (".units tbody tr::before", ("order: 3", "flex-basis: 100%"),
     "a break after the scores"),
    (".units td.c-open", ("order: 4",), "open items and branches on one line"),
    (".units td.c-branch", ("order: 4",), "branches beside the open items"),
    (".units td.c-open br", ("display: none",), "the open items on one line"),
    (".units tbody tr::after", ("order: 5", "flex-basis: 100%"), "a break before the last line"),
    (".units td.c-meta", ("order: 7", "color: var(--muted)"), "a muted last line"),
    (".units td.c-meta.c-new", ("order: 6",), "the newest round first on the last line"),
    (".units td.empty", ("display: none",), "a cell with nothing to show left out"),
    (".tablebox", ("overflow: visible",), "no box that scrolls sideways"),
    (".tiles", ("grid-template-columns: repeat(3, minmax(0, 1fr))",), "three tiles to a row"),
    (".wide", ("display: none",), "the wide blocks giving way to their folds"),
    (".fold", ("display: block",), "the folds shown"),
)
# On a phone the notes and the two blocks under the table are closed details elements
# (class fold), one line each, in place of their wide forms (class wide): (the fold's
# summary, the pattern of the wide form's content).
FOLDS = (
    ("Notes", r'<ol class="notes wide" type="a">(.*?)</ol>'),
    ("The standard", r'<h2 id="h-standard">The standard</h2>(.*?)</section>'),
    ("How this page was built",
     r'<h2 id="h-built">How this page was built</h2>(.*?)</section>'),
)


def _font_rem(rules: list[tuple[str, str]], selector: str) -> float | None:
    sizes = [float(m.group(1)) for s, b in rules if s == selector
             for m in [re.search(r"font-size: ([0-9.]+)rem", b)] if m]
    return sizes[-1] if sizes else None


def fold_problems(page: str) -> list[str]:
    """Each fold present, closed, holding the same text as its wide form, which a wide
    screen shows and a phone hides; the folds hidden on a wide screen; on a phone the tiles'
    numbers and labels smaller than on a wide screen."""
    found = []
    css = "\n".join(progress.inline_blocks(page, "style"))
    narrow = css_block(css, NARROW)
    wide = css_rules(css.replace(NARROW + " {" + narrow + "}", "", 1) if narrow else css)
    # What a wide screen hides it hides there only, and the same for a phone.
    for selector in WIDE_HIDES:
        if not any(selector in [p.strip() for p in s.split(",")] and _HIDES.search(b)
                   for s, b in wide):
            found.append(f"'{selector}' is not hidden on a wide screen")
    for selector, body in wide:
        if _HIDES.search(body):
            found += [f"'{part.strip()}' is hidden on a wide screen, not on a phone only"
                      for part in selector.split(",") if part.strip() in PHONE_HIDES]
    for selector, body in css_rules(narrow or ""):
        if _HIDES.search(body):
            found += [f"'{part.strip()}' is hidden on a phone, not on a wide screen only"
                      for part in selector.split(",") if part.strip() in WIDE_HIDES]
    small = css_rules(narrow or "")
    for selector in (".tile .n", ".tile .l"):
        big, phone = _font_rem(wide, selector), _font_rem(small, selector)
        if big is None or phone is None or phone >= big:
            found.append(f"{NARROW}: {selector} not smaller than on a wide screen "
                         f"({phone} rem against {big} rem)")
    for title, pattern in FOLDS:
        fold = re.search(r'<details class="card fold"([^>]*)><summary>' + re.escape(title)
                         + r"</summary>(.*?)</details>", page, flags=re.S)
        whole = re.search(pattern, page, flags=re.S)
        if fold is None:
            found.append(f"no fold '{title}' for a phone")
            continue
        if re.search(r"\bopen\b", fold.group(1)):
            found.append(f"the fold '{title}' is open by default")
        if re.search(r'\shidden\b|\saria-hidden="true"', fold.group(1)) or re.search(
                r'<[a-z]+\b[^>]*(?:\shidden\b|\saria-hidden="true")', fold.group(2)):
            found.append(f"the fold '{title}' or a part of it is hidden")
        if re.search(r'\sid="', fold.group(2)):
            found.append(f"the fold '{title}' repeats ids of its wide form")
        if whole is None or plain(fold.group(2)) != plain(whole.group(1)):
            found.append(f"the fold '{title}' does not hold the text of its wide form")
    if '<div class="grid2 wide">' not in page:
        found.append("the blocks under the table are not marked wide")
    # Every link to a note (the header row's letters, Overall's) is a letter in a <sup>
    # that a phone hides, since the notes it links to fold there.
    # What stands before each such link, from the last tag on, is that <sup> alone.
    for link in re.finditer(r'<a\b[^>]*\bhref="#note-', page):
        before = page[page.rfind("<", 0, link.start()):link.start()]
        if not re.fullmatch(r'<sup\b[^>]*\bclass="(?:[^"]*\s)?nm[\s"][^>]*>\s*', before):
            found.append(f"a note letter shown on a phone, where its note is folded: "
                         f"{before.strip()[:60]}")
    return found


def state_twice_on_wide(page: str) -> str:
    """The plant: the state's copy shown on a wide screen too, beside its own column."""
    return page.replace(".units th .m { display: none; }\n", "", 1)


def state_hidden_on_wide(page: str) -> str:
    """The plant: the State column hidden on a wide screen too."""
    return page.replace(NARROW + " {", ".units td.c-state { display: none; }\n" + NARROW + " {",
                        1)


def fold_missing(page: str) -> str:
    """The plant: no fold for the standard."""
    return re.sub(r'<details class="card fold"><summary>The standard</summary>.*?</details>',
                  "", page, count=1, flags=re.S)


def fold_hidden(page: str) -> str:
    """The plant: the standard's fold hidden."""
    return page.replace('<details class="card fold"><summary>The standard</summary>',
                        '<details class="card fold" hidden><summary>The standard</summary>', 1)


def fold_with_ids(page: str) -> str:
    """The plant: the notes' fold keeping the ids of the wide notes."""
    at = page.index('<details class="card fold"><summary>Notes</summary>')
    return page[:at] + page[at:].replace("<li>", '<li id="note-a">', 1)


def marker_without_class(page: str) -> str:
    """The plant: a note letter that a phone shows (the first, Overall's)."""
    return page.replace('<sup class="nm">', "<sup>", 1)


def fold_open(page: str) -> str:
    """The plant: the notes' fold open by default."""
    return page.replace('<details class="card fold"><summary>Notes</summary>',
                        '<details class="card fold" open><summary>Notes</summary>', 1)


def fold_short(page: str) -> str:
    """The plant: a note left out of the notes' fold."""
    at = page.index('<details class="card fold"><summary>Notes</summary>')
    end = page.index("</ol>", at)
    last = page.rindex("<li>", at, end)
    return page[:last] + page[end:]


def wide_kept(page: str) -> str:
    """The plant: the wide blocks shown on a phone beside their folds."""
    return _narrow_edit(page, "  .wide, .nm { display: none; }", "  .nm { display: none; }")


def tiles_four_tall(page: str) -> str:
    """The plant: the tiles without their phone rule, as many to a row as fit."""
    return _narrow_edit(page, "  .tiles { grid-template-columns: repeat(3, minmax(0, 1fr));",
                        "  .tiles {")


def tiles_large(page: str) -> str:
    """The plant: the tiles' numbers as large on a phone as on a wide screen."""
    return _narrow_edit(page, "  .tile .n { font-size: 1.375rem; }", "")


# The class that places each column's cell on its line of a card, after the unit's.
CARD_CLASS = ("c-state", "c-score", "c-score", "c-gap", "c-open", "c-branch", "c-conf",
              "c-meta", "c-meta c-new", "c-meta")


# The properties whose value sets a width; a length in them beyond a phone is fixed.
WIDTHS = frozenset(("width", "min-width", "inline-size", "min-inline-size", "flex",
                    "flex-basis", "grid", "grid-template", "grid-template-columns",
                    "grid-auto-columns", "column-width", "margin", "margin-left",
                    "margin-right", "margin-inline", "margin-inline-start", "margin-inline-end",
                    "padding", "padding-left", "padding-right", "padding-inline",
                    "padding-inline-start", "padding-inline-end"))
_REM = {"px": 1 / 16, "rem": 1.0, "em": 1.0, "ch": 0.5}  # ch: about half an em


def _fixed_rem(value: str) -> float:
    """The fixed width a value asks for, in rem: its lengths summed, a repeat(N, ...) taken
    N times (once for auto-fill and auto-fit), the maximum of a minmax() left out, a min()
    with a relative length taken as none, the floor of a clamp()."""
    def least(match: re.Match) -> str:
        # min(...): a length relative to the box (100%, 1fr) bounds it by the phone.
        args = [a.strip() for a in match.group(1).split(",")]
        if not all(re.fullmatch(r"[0-9.]+(?:px|rem|em|ch)", a) for a in args):
            return "0px"
        return min(args, key=_fixed_rem)

    value = re.sub(r"\bmin\(([^()]*)\)", least, value)
    value = re.sub(r"\bclamp\(\s*([^,()]+),[^()]*\)", r"\1", value)  # its floor
    value = re.sub(r"minmax\(\s*([^,]+),[^)]*\)", r"\1", value)

    def repeat(match: re.Match) -> str:
        times = int(match.group(1)) if match.group(1).isdigit() else 1
        return " ".join([match.group(2)] * times)

    value = re.sub(r"repeat\(\s*([a-z0-9-]+)\s*,([^()]*)\)", repeat, value)
    return sum(float(n) * _REM[u] for n, u in re.findall(r"(?<![\w.-])([0-9.]+)(px|rem|em|ch)\b",
                                                          value))


def card_problems(page: str) -> list[str]:
    """Under 43.75rem each row is a compact card (ADR-040, amendment of site-2): the narrow
    rule makes the lines of CARD_RULES and hides the header row (visually); every cell
    names its column for screen readers (data-label, a column name hidden from sight but
    never removed) and keeps its role; the unit's cell holds its kind and a copy of the
    state; each cell has the class of its line; Train and Test always show; no fixed width
    beyond a phone outside the table's box."""
    found = []
    if '<meta name="viewport" content="width=device-width, initial-scale=1">' not in page:
        found.append("no viewport meta element")
    css = "\n".join(progress.inline_blocks(page, "style"))
    narrow = css_block(css, NARROW)
    if narrow is None:
        found.append(f"no rule {NARROW}: on a phone the table stays a table")
    else:
        rules = css_rules(narrow)
        for selector, declarations, what in CARD_RULES:
            if not _rule(rules, selector, *declarations):
                found.append(f"{NARROW}: no {what} ({selector} {{{'; '.join(declarations)}}})")
        found += fold_problems(page)
        for selector, body in rules:
            if "td" in selector and "::before" in selector and re.search(
                    r"display: none|content: none|content: \"\"|visibility: hidden", body):
                found.append(f"{NARROW}: '{selector}' takes a column's name from screen "
                             "readers too; hide it from sight only")
            # A name hidden from sight (clipped) takes no room on the card.
            if "td" in selector and "::before" in selector and re.search(
                    r"white-space: (?:nowrap|pre)(?![\w-])|text-wrap(?:-mode)?: nowrap",
                    body) and "clip-path: inset(50%)" not in body:
                found.append(f"{NARROW}: '{selector}' keeps a column's name on one line, "
                             "which can push its cell past the card")
    for selector, body in css_rules(without_blocks(css, ("@media (min-width", "@media print"))):
        for prop, value in re.findall(r"([a-z-]+)\s*:\s*([^;]+)", body):
            if prop not in WIDTHS:
                continue
            parts = value.split()
            if prop == "flex" and len(parts) == 3 and re.fullmatch(r"[0-9.]+", parts[1]) \
                    and float(parts[1]) > 0:
                continue  # a basis that may shrink
            if _fixed_rem(value) > PHONE_REM:
                found.append(f"'{selector} {{{prop}: {value.strip()}}}': a fixed width beyond "
                             f"a phone ({PHONE_REM}rem)")
            if re.search(r"(?<![\w.-])[0-9.]+[dsl]?(?:vw|vi|vmax|vmin)\b", value):
                found.append(f"'{selector} {{{prop}: {value.strip()}}}': a width in viewport "
                             "units, which count the scroll bar and not the padding")
    for selector, body in css_rules(css):
        for prop, value in re.findall(r"([a-z-]+)\s*:\s*([^;]+)", body):
            if re.search(r"!\s*important", value, flags=re.I) and selector != "[hidden]" \
                    and prop not in (
                    "animation", "transition", "scroll-behavior"):
                found.append(f"'{selector} {{{prop}: {value.strip()}}}': !important can undo "
                             "the narrow rule from anywhere")
    if narrow is not None:
        after = css[css.index(NARROW) + len(NARROW):]
        after = after[after.index("{") + len(narrow) + 2:]
        later = [s for s, _ in css_rules(after) if re.search(
            r"\.units|\.tablebox|#units|\[role|(?<![\w.#-])(?:table|thead|tbody|tr|th|td)\b",
            s)]
        if later:
            found.append(f"rules after {NARROW} that may undo it: {', '.join(later)}")
    head = re.search(r"<thead\b[^>]*><tr\b[^>]*>(.*?)</tr></thead>", page, flags=re.S)
    headers = [plain(re.sub(r"<sup\b[^>]*>.*?</sup>", "", h, flags=re.S))
               for h in re.findall(r'<th scope="col"[^>]*>(.*?)</th>', head.group(1),
                                   flags=re.S)] if head else []
    if 'role="table"' not in page or '<thead role="rowgroup"><tr role="row">' not in page:
        found.append("the table or its header row without its role")
    if not headers:
        found.append("no header row")
    elif re.findall(r'<th scope="col"[^>]*\baria-colindex="([0-9]+)"', head.group(1)) != [
            str(n) for n in range(1, len(headers) + 1)]:
        found.append("a header without its column's number (aria-colindex)")
    count = re.search(r'<table\b[^>]*\baria-colcount="([0-9]+)"', page)
    if headers and (count is None or int(count.group(1)) != len(headers)):
        found.append(f"the table does not state its {len(headers)} columns (aria-colcount)")
    for row in body_rows(page):
        unit = re.search(r'<th scope="row"[^>]*><code>([^<]*)</code>', row)
        name = unit.group(1) if unit else "?"
        cells = re.findall(r"<(th|td)\b([^>]*)>", row)
        if not cells or cells[0][0] != "th" or 'scope="row"' not in cells[0][1]:
            found.append(f"{name}: the row does not start with its unit")
            continue
        # A card's CSS display drops the table's semantics: the roles keep them.
        roles = [re.search(r'\brole="([^"]*)"', a) for _, a in cells]
        if not re.match(r'<tr\b[^>]*\brole="row"', row) or [
                r.group(1) if r else None for r in roles] != ["rowheader"] + ["cell"] * (
                len(cells) - 1):
            found.append(f"{name}: a row or cell without its role")
        if len(cells) != len(headers):
            found.append(f"{name}: {len(cells)} cells under {len(headers)} columns")
        # A card leaves cells out of the accessibility tree: each cell names its column's
        # number, so table navigation keeps each value under its own header.
        numbers = [re.search(r'\baria-colindex="([0-9]+)"', a) for _, a in cells]
        if [int(n.group(1)) if n else None for n in numbers] != list(range(1, len(cells) + 1)):
            found.append(f"{name}: a cell without its column's number (aria-colindex)")
        kind = re.search(r'<th scope="row"[^>]*>.*?</th>', row, flags=re.S)
        if not kind or '<span class="chip">' not in kind.group(0):
            found.append(f"{name}: the unit's cell does not hold its kind")
        state = re.search(r'<td\b[^>]*\bclass="c-state"[^>]*><div><span class="pill '
                          r'([^"]*)">([^<]*)</span>', row)
        copy = re.search(r'<span class="pill ([^"]*) m"><span class="vh">State: </span>'
                         r'([^<]*)</span>', kind.group(0) if kind else "")
        if not state or not copy or copy.groups() != state.groups():
            found.append(f"{name}: the first line of the card does not hold the row's state")
        for number, (_, attrs) in enumerate(cells[1:], 1):
            label = re.search(r'\bdata-label="([^"]*)"', attrs)
            if label is None:
                found.append(f"{name}: cell {number + 1} has no data-label")
            elif number < len(headers) and html.unescape(label.group(1)) != headers[number]:
                found.append(f"{name}: cell {number + 1} says '{label.group(1)}', its column "
                             f"is '{headers[number]}'")
            classes = re.search(r'\bclass="([^"]*)"', attrs)
            classes = classes.group(1).split() if classes else []
            wanted = CARD_CLASS[number - 1].split() if number <= len(CARD_CLASS) else []
            if any(c not in classes for c in wanted):
                found.append(f"{name}: cell {number + 1} without its line's class "
                             f"{CARD_CLASS[number - 1]}")
            if label and label.group(1) in ("Train", "Test") and "empty" in classes:
                found.append(f"{name}: the cell {label.group(1)} is left out of the card")
    return found


def without_narrow_rule(page: str) -> str:
    """The plant: the stylesheet without its rule for phones."""
    css = "\n".join(progress.inline_blocks(page, "style"))
    inner = css_block(css, NARROW)
    assert inner is not None, "the page has no narrow rule to take away"
    return page.replace(NARROW + " {" + inner + "}", "", 1)


def cell_without_label(page: str) -> str:
    """The plant: the first cell of the body without its data-label."""
    at = page.index("<tbody")
    return page[:at] + re.sub(r' data-label="[^"]*"', "", page[at:], count=1)


def label_not_its_column(page: str) -> str:
    """The plant: a cell that names another column."""
    return page.replace('data-label="Train"', 'data-label="Test"', 1)


def table_without_count(page: str) -> str:
    """The plant: the table without its column count."""
    return page.replace(' aria-colcount="11"', "", 1)


def cell_without_number(page: str) -> str:
    """The plant: a cell of the body without its column's number."""
    at = page.index("<tbody")
    return page[:at] + re.sub(r' aria-colindex="2"', "", page[at:], count=1)


def cell_without_role(page: str) -> str:
    """The plant: a cell of the body without its role, which a card's display drops."""
    at = page.index("<tbody")
    return page[:at] + page[at:].replace(' role="cell"', "", 1)


def _narrow_edit(page: str, old: str, new: str) -> str:
    """The page with one text of its narrow rule replaced."""
    css = "\n".join(progress.inline_blocks(page, "style"))
    inner = css_block(css, NARROW)
    assert inner is not None and old in inner, f"the narrow rule has no {old!r}"
    return page.replace(inner, inner.replace(old, new, 1), 1)


def state_not_on_top(page: str) -> str:
    """The plant: a card whose first line lacks the state (its copy taken out)."""
    return re.sub(r'<span class="pill [^"]* m"><span class="vh">State: </span>[^<]*</span>',
                  "", page, count=1)


def scores_apart(page: str) -> str:
    """The plant: Train and Test each on a line of its own."""
    return _narrow_edit(page, "order: 2; flex: 1 1 0;", "order: 2; flex-basis: 100%;")


def open_on_two_lines(page: str) -> str:
    """The plant: the open items' line break kept on a card."""
    return _narrow_edit(page, ".units td.c-open br { display: none; }", "")


def last_line_not_last(page: str) -> str:
    """The plant: the muted cells without their place at the end of the card."""
    return _narrow_edit(page, ".units td.c-meta { order: 7;", ".units td.c-meta {")


def newest_not_first(page: str) -> str:
    """The plant: the newest round without its place first on the last line."""
    return _narrow_edit(page, "  .units td.c-meta.c-new { order: 6; }\n", "")


def name_hidden_from_readers(page: str) -> str:
    """The plant: the column names of the last line removed, not hidden from sight."""
    return _narrow_edit(page, "  .units td.empty {",
                        "  .units td.c-meta::before { display: none; }\n  .units td.empty {")


def score_left_out(page: str) -> str:
    """The plant: an empty Train cell left out of its card."""
    return re.sub(r'class="num c-score"( data-label="Train")', r'class="num c-score empty"\1',
                  page, count=1)


def cell_off_its_line(page: str) -> str:
    """The plant: a cell without the class that places it on its line."""
    return page.replace('class="c-open"', 'class=""', 1)


def fixed_width(page: str) -> str:
    """The plant: a table with a fixed minimum width, wider than a phone."""
    return page.replace("</style>", ".units { min-width: 60rem; }\n</style>", 1)


def fixed_tracks(page: str) -> str:
    """The plant: a grid of fixed tracks wider than a phone."""
    return page.replace("</style>", ".tiles { grid-template-columns: repeat(4, 12rem); }\n"
                        "</style>", 1)


def width_in_ch(page: str) -> str:
    """The plant: a width in characters wider than a phone."""
    return page.replace("</style>", ".overall { min-width: 120ch; }\n</style>", 1)


def wide_padding(page: str) -> str:
    """The plant: a padding wider than a phone."""
    return page.replace("</style>", ".overall { padding-left: 25rem; }\n</style>", 1)


def width_in_vw(page: str) -> str:
    """The plant: a width of the whole viewport, which its padding overflows."""
    return page.replace("</style>", ".overall { width: 100vw; }\n</style>", 1)


def important_before_narrow(page: str) -> str:
    """The plant: a rule before the narrow block that undoes it with !important."""
    return page.replace(NARROW + " {", ".units tbody tr { display: table-row !important; }\n"
                        + NARROW + " {", 1)


def table_after_narrow(page: str) -> str:
    """The plant: a rule after the narrow block that names the table by its id."""
    return page.replace("</style>", "#units tr { display: table-row; }\n</style>", 1)


def rule_after_narrow(page: str) -> str:
    """The plant: a rule after the narrow block that makes rows table rows again."""
    return page.replace("</style>", ".units tbody tr { display: table-row; }\n</style>", 1)


# The colour tokens of the stylesheet and the pairs in which the page shows them: text on
# its backgrounds at 4.5:1 (WCAG 2 AA), focus rings, control borders and the bar's classes
# at 3:1 (non-text contrast). Each pair holds in the light and the dark theme.
TEXT, NON_TEXT = 4.5, 3.0
PAIRS = (
    *((fg, bg, TEXT) for fg in ("text", "muted", "link")
      for bg in ("page", "surface", "surface-2")),
    ("muted", "none-bg", TEXT),
    *((f"{k}-fg", f"{k}-bg", TEXT) for k in ("test", "train", "none", "branch", "stale")),
    *(("focus", bg, NON_TEXT) for bg in ("page", "surface", "surface-2")),
    ("control", "surface", NON_TEXT),
    ("control", "page", NON_TEXT),  # the filter bar stands on the page
    *((f"bar-{n}", "surface", NON_TEXT) for n in (1, 2, 3, 4)),
)
BAR_STEPS = ("bar-1", "bar-2", "bar-3", "bar-4")  # strict first: the most contrast first
DARK = "@media (prefers-color-scheme: dark)"
# The properties that take a colour (these and every property named ...-color), and the
# words of their values that are not colours: a colour there is a token, var(--name), or
# one of the words below.
COLOUR_PROPERTIES = frozenset((
    "color", "background", "border", "border-top", "border-right", "border-bottom",
    "border-left", "border-block", "border-block-start", "border-block-end",
    "border-inline", "border-inline-start", "border-inline-end", "outline", "box-shadow",
    "text-decoration", "fill", "stroke", "column-rule", "text-shadow", "text-emphasis"))
NOT_COLOURS = frozenset((
    "transparent", "currentcolor", "inherit", "initial", "unset", "revert", "none",
    "solid", "dashed", "dotted", "double", "groove", "ridge", "inset", "outset", "hidden",
    "auto", "thin", "medium", "thick", "underline", "overline", "line-through", "wavy",
    "from-font", "important"))
_HEX = r"#[0-9a-fA-F]{6}"


def luminance(colour: str) -> float:
    """The relative luminance of WCAG 2 of a colour #rrggbb."""
    channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(one: str, two: str) -> float:
    light, dark = sorted((luminance(one), luminance(two)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def themes(page: str) -> dict[str, dict[str, str]]:
    """The colour tokens of the light theme (the first :root block) and of the dark one
    (the :root block of the dark media rule)."""
    css = "\n".join(progress.inline_blocks(page, "style"))
    dark_media = css_block(css, DARK)
    found = {}
    for name, block in (("light", css_block(css, ":root")),
                        ("dark", css_block(dark_media, ":root") if dark_media else None)):
        found[name] = dict(re.findall(r"--([a-z0-9-]+)\s*:\s*(" + _HEX + r")\s*;", block or ""))
    return found


def contrast_problems(page: str) -> list[str]:
    """Every pair of PAIRS at its minimum in both themes; the bar's steps ordered by their
    contrast with the surface, strict first, in both; no colour written outside the tokens
    (ADR-040, amendment of site-2)."""
    found = []
    tokens = themes(page)
    for theme, values in tokens.items():
        missing = sorted({n for pair in PAIRS for n in pair[:2]} - set(values))
        if missing:
            found.append(f"{theme}: no colour token {', '.join(missing)}")
            continue
        for fg, bg, minimum in PAIRS:
            ratio = contrast(values[fg], values[bg])
            if ratio < minimum:
                found.append(f"{theme}: --{fg} on --{bg} is {ratio:.2f}:1, under {minimum}:1")
        steps = [contrast(values[n], values["surface"]) for n in BAR_STEPS]
        if any(a <= b for a, b in zip(steps, steps[1:], strict=False)):
            found.append(f"{theme}: the bar's classes are not ordered by contrast, strict "
                         f"first ({', '.join(f'{s:.2f}' for s in steps)})")
    css = "\n".join(progress.inline_blocks(page, "style"))
    for prelude in (DARK, ":root"):
        inner = css_block(css, prelude)
        if inner is not None:
            css = css.replace(inner, "", 1)
    for stray in re.findall(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|"
                            r"color|color-mix|light-dark)\(", css):
        found.append(f"a colour outside the tokens: {stray.strip()}")
    for selector, body in css_rules(css):
        for prop, value in re.findall(r"([a-z-]+)\s*:\s*([^;]+)", body):
            if prop not in COLOUR_PROPERTIES and not prop.endswith("-color"):
                continue
            words = re.sub(r"var\(--[a-z0-9-]+\)|-?[0-9.]+[a-z%]*", " ", value.lower())
            for word in re.findall(r"[a-z][a-z-]*", words):
                if word not in NOT_COLOURS:
                    found.append(f"a colour outside the tokens: '{selector} {{{prop}: "
                                 f"{value.strip()}}}'")
    for stray in re.findall(r'\s(?:fill|stroke|color|bgcolor)="[^"]*"', page):
        found.append(f"a colour in the markup, outside the tokens: {stray.strip()}")
    return found


def colour_in_longhand(page: str) -> str:
    """The plant: a colour named in a property the first list did not hold."""
    return page.replace("</style>", ".tile { border-inline-start: 2px solid teal; }\n</style>", 1)


def with_token(page: str, theme: str, name: str, value: str) -> str:
    """A plant: one colour token of one theme set to `value`."""
    css = "\n".join(progress.inline_blocks(page, "style"))
    block = css_block(css, ":root") if theme == "light" else css_block(
        css_block(css, DARK) or "", ":root")
    assert block, f"no {theme} theme"
    changed = re.sub(rf"(--{re.escape(name)}\s*:\s*){_HEX}", rf"\g<1>{value}", block, count=1)
    assert changed != block, f"no token --{name} in the {theme} theme"
    return page.replace(block, changed, 1)


def swapped_steps(page: str) -> str:
    """The plant: two steps of the bar swapped in the light theme."""
    light = themes(page)["light"]
    swapped = with_token(page, "light", "bar-2", light["bar-3"])
    return with_token(swapped, "light", "bar-3", light["bar-2"])


def stray_colour(page: str) -> str:
    """The plant: a colour written outside the tokens."""
    return page.replace("</style>", ".tile { color: #777777; }\n</style>", 1)


def named_colour(page: str) -> str:
    """The plant: a colour named, in a border."""
    return page.replace("</style>", ".tile { border: 1px solid silver; }\n</style>", 1)


def colour_function(page: str) -> str:
    """The plant: a colour by a function of CSS Color 4."""
    return page.replace("</style>", ".tile { outline: 2px solid oklch(0.6 0.1 250); }\n"
                        "</style>", 1)


CONTRAST_PLANTS = (
    ("a muted text too light", lambda p: with_token(p, "light", "muted", "#9aa1aa")),
    ("a dark theme's link too dark", lambda p: with_token(p, "dark", "link", "#2d5da8")),
    ("two steps of the bar swapped", swapped_steps),
    ("a colour outside the tokens", stray_colour),
    ("a colour named, in a border", named_colour),
    ("a colour by a function of CSS Color 4", colour_function),
    ("a colour named in a longhand of a border", colour_in_longhand),
)
NOJS_PLANTS = (
    ("a row hidden until the script shows it", hidden_row),
    ("a score written by the script", scripted_score),
    ("the filter bar shown without the script", shown_filters),
    ("a control without a label", unlabelled_control),
    ("the rows' group hidden until a script shows it", hidden_table),
    ("a rule of the stylesheet that hides the rows", rows_hidden_by_style),
    ("the gap with the other sign, arrow and words", gap_reversed),
    ("a sealed score whose split is not named", split_left_out),
    ("the Overall's columns under each other's headings", overall_swapped),
    ("the units' section hidden", section_hidden),
    ("the table inside a closed details element", table_folded),
    ("a rule that hides the rows, without spaces", rows_hidden_tightly),
    ("the rows clipped to nothing", rows_clipped),
    ("the units' section hidden from screen readers", section_unread),
)
CARD_PLANTS = (
    ("no narrow rule", without_narrow_rule),
    ("a cell without its label", cell_without_label),
    ("a label that is not its column's", label_not_its_column),
    ("a table with a fixed minimum width", fixed_width),
    ("a cell without its role", cell_without_role),
    ("a card whose first line lacks the state", state_not_on_top),
    ("Train and Test on lines of their own", scores_apart),
    ("the open items on two lines", open_on_two_lines),
    ("the muted cells not last", last_line_not_last),
    ("column names removed for screen readers", name_hidden_from_readers),
    ("an empty Train left out of its card", score_left_out),
    ("a cell without its line's class", cell_off_its_line),
    ("a grid of fixed tracks wider than a phone", fixed_tracks),
    ("a width in characters wider than a phone", width_in_ch),
    ("a rule after the narrow block that undoes it", rule_after_narrow),
    ("no fold for the standard", fold_missing),
    ("the notes' fold open by default", fold_open),
    ("a note left out of the notes' fold", fold_short),
    ("the wide blocks shown on a phone beside their folds", wide_kept),
    ("the tiles without their phone rule", tiles_four_tall),
    ("the tiles' numbers as large as on a wide screen", tiles_large),
    ("the state's copy shown on a wide screen too", state_twice_on_wide),
    ("the State column hidden on a wide screen too", state_hidden_on_wide),
    ("the newest round not first on the last line", newest_not_first),
    ("a cell without its column's number", cell_without_number),
    ("a padding wider than a phone", wide_padding),
    ("a width in vw", width_in_vw),
    ("a rule before the narrow block with !important", important_before_narrow),
    ("a rule after the narrow block that names the table by its id", table_after_narrow),
    ("the gap's name beside its value", lambda p: _narrow_edit(
        p, "  .units td.c-gap::before { display: block; margin-right: 0; }\n", "")),
    ("the column names kept on one line", lambda p: _narrow_edit(
        p, "content: attr(data-label);", "content: attr(data-label); white-space: nowrap;")),
    ("the standard's fold hidden", fold_hidden),
    ("the notes' fold keeping the ids of the wide notes", fold_with_ids),
    ("a note letter shown on a phone", marker_without_class),
    ("the table without its column count", table_without_count),
)


# -- a page with scores, for the checks above and for screenshots ----------------------


def _round(name: str, unit: str, number: int, split: str, hashes: dict, right: int,
           outputs: tuple[int, int, int, int]) -> dict:
    """An example of round@0 made over: its unit, number, split, hashes, the cells right
    of its scored line and its outputs (strict, lenient, produced, gold)."""
    record = example_round(name)
    record["unit"], record["round"] = unit, number
    record["conditions"].update(hashes, split=split)
    if split != "sealed":  # only a sealed round names its freeze tag (round@0, read-1d)
        record["conditions"]["freeze"] = None
    if split == "train":  # a train round holds no kit sets (ADR-046, decision 8)
        record["conditions"]["kit_sets"] = None
    record["kits"]["by_split"] = {split: record["kits"]["count"]}
    line, _ = roundfiles.scored_line(record["lines"])
    line["build"]["twin"]["cells"]["right"] = right
    line["build"]["twin"]["outputs"].update(zip(roundfiles.OUTPUT_CLASSES, outputs,
                                                strict=True))
    return record


def scored_repository(root: Path, into: Path) -> Path:
    """A repository of the commit's files with round records on four rows, each in another
    state: tfl-ae-summary scored on test (train, dev, sealed; a gap), tfl-demographics on
    dev only, tfl-vitals-by-visit with a test round on older code, and the module
    mod-ae-emergence on train on older code."""
    base = repository_with_rounds(root, into.parent / (into.name + "-hashes"), [])
    now = {unit: current_hashes(base, unit) for unit in ("tfl-ae-summary", "tfl-demographics")}
    older = example_round()["conditions"]
    older = {name: older[name] for name in ("unit", "core", "machine")}
    records = [
        _round("dev-table-family", "tfl-ae-summary", 1, "train", now["tfl-ae-summary"], 300,
               (3, 4, 4, 5)),
        _round("dev-table-family", "tfl-ae-summary", 2, "dev", now["tfl-ae-summary"], 310,
               (4, 4, 5, 5)),
        _round("sealed-table-family", "tfl-ae-summary", 3, "sealed", now["tfl-ae-summary"],
               302, (3, 4, 4, 5)),
        _round("dev-table-family", "tfl-demographics", 1, "dev", now["tfl-demographics"], 352,
               (4, 5, 5, 5)),
        _round("dev-table-family", "tfl-vitals-by-visit", 1, "train", older, 240,
               (2, 3, 4, 5)),
        _round("sealed-table-family", "tfl-vitals-by-visit", 2, "test", older, 228,
               (1, 3, 4, 5)),
        _round("train-module", "mod-ae-emergence", 1, "train", older, 64, (0, 1, 1, 1)),
    ]
    return repository_with_rounds(root, into, records)


def _held(name: str, page: str, problems: Callable[[str], list[str]],
          plants: tuple, out: Callable[[str], None]) -> bool:
    """One page held to a check, and each plant of the check found on it."""
    found = problems(page)
    out(f"  {name}: {len(found)} problems")
    for problem in found:
        out(f"    {problem}")
    ok = not found
    for what, plant in plants:
        planted = plant(page)
        caught = planted != page and bool(problems(planted))
        out(f"  planted on {name}: {what}: {'found' if caught else 'NOT FOUND'}")
        ok = ok and caught
    return ok


def _two_pages(root: Path, scratch: Path, out: Callable[[str], None]
               ) -> list[tuple[str, str, dict]]:
    """The page of the checkout's HEAD, and the page of a repository with scored rounds."""
    pages = []
    for name, folder, repository in (
            ("the checkout's page", "checkout", root),
            ("the scored page", "scored", scored_repository(root, scratch / "scored"))):
        site = scratch / f"site-{folder}"
        done = run_build(repository, site, api=root / FIXTURES / "api")
        out(f"  {name}: build exit {done.returncode}: {done.stdout.strip()}")
        if done.returncode != 0:
            out(done.stderr.strip())
            return []
        pages.append((name, (site / "index.html").read_text(encoding="ascii"),
                      json.loads((site / "progress.json").read_text(encoding="ascii"))))
    return pages


def nojs_check(root: Path, out: Callable[[str], None]) -> bool:
    """The reading without scripts, on both pages; the plants on the scored page."""
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-nojs-") as scratch:
        pages = _two_pages(root, Path(scratch), out)
        ok = bool(pages)
        for name, page, data in pages:
            plants = NOJS_PLANTS if name == "the scored page" else ()
            ok = _held(name, page, lambda p, d=data: nojs_problems(p, d), plants, out) and ok
    return ok


def cards_check(root: Path, out: Callable[[str], None]) -> bool:
    """The card layout, on both pages; the plants on the scored page."""
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-cards-") as scratch:
        pages = _two_pages(root, Path(scratch), out)
        ok = bool(pages)
        for name, page, _ in pages:
            plants = CARD_PLANTS if name == "the scored page" else ()
            ok = _held(name, page, card_problems, plants, out) and ok
    return ok


def contrast_check(root: Path, out: Callable[[str], None]) -> bool:
    """The colour tokens of the page of the checkout's HEAD, and their plants."""
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-contrast-") as scratch:
        site = Path(scratch) / "site"
        done = run_build(root, site, api=root / FIXTURES / "api")
        out(f"  build: exit {done.returncode}: {done.stdout.strip()}")
        if done.returncode != 0:
            out(done.stderr.strip())
            return False
        page = (site / "index.html").read_text(encoding="ascii")
        for theme, values in themes(page).items():
            worst = min(((contrast(values[f], values[b]) / m, f, b) for f, b, m in PAIRS
                         if f in values and b in values), default=None)
            if worst:
                out(f"  {theme}: {len(values)} tokens; the closest pair --{worst[1]} on "
                    f"--{worst[2]}, {contrast(values[worst[1]], values[worst[2]]):.2f}:1")
        return _held("the page", page, contrast_problems, CONTRAST_PLANTS, out)


def demo_command(argv: list[str]) -> int:
    """`python -m specfirst.progressgate demo OUT [BUILT_AT]`: the scored page of the
    checks above, built into OUT (for the screenshots of the report)."""
    if len(argv) not in (1, 2):
        print("usage: python -m specfirst.progressgate demo OUT [YYYY-MM-DDTHH:MM:SSZ]")
        return 2
    from specfirst.paths import repo_root

    root = repo_root()
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-demo-") as scratch:
        repository = scored_repository(root, Path(scratch) / "scored")
        done = run_build(repository, Path(argv[0]), api=root / FIXTURES / "api",
                         built_at=argv[1] if len(argv) == 2 else BUILT_AT)
    print(done.stdout.strip() or done.stderr.strip())
    return done.returncode


# The times after the build at which the label is read, and what it must say.
AFTER_BUILD = (("0 h", 0, "Fresh"), ("25 h", 25 * HOUR_MS, "Fresh"),
               ("26 h", 26 * HOUR_MS, "Fresh"), ("26 h 1 s", 26 * HOUR_MS + 1000, "Stale"),
               ("27 h", 27 * HOUR_MS, "Stale"), ("30 d", 30 * 24 * HOUR_MS, "Stale"))


def script_problems(page: str) -> list[str]:
    """The page has one script, and it is the one pinned beside the rule it carries out
    (progress.SCRIPT_SHA256, progress.freshness): the build writes no value into it (the
    time of the build stands in the label's data-built-ms), and a template whose script
    changed without the pin and the rule is seen (review of site-1, pass 2, P2-1)."""
    scripts = progress.inline_blocks(page, "script")
    if len(scripts) != 1:
        return [f"the page has {len(scripts)} scripts, not one"]
    digest = hashlib.sha256(scripts[0].encode("ascii")).hexdigest()
    if digest != progress.SCRIPT_SHA256:
        return [f"the page's script (SHA-256 {digest[:12]}) is not the one whose rule "
                f"progress.freshness holds ({progress.SCRIPT_SHA256[:12]})"]
    return []


def with_template_script_changed(repository: Path) -> None:
    """The plant: a committed template whose script says Fresh when the build is stale."""
    path = repository / progress.TEMPLATE
    text = path.read_text(encoding="ascii")
    changed = text.replace('(stale ? "Stale: " : "Fresh: ")', '(stale ? "Fresh: " : "Stale: ")')
    assert changed != text, "the template's script has no label words to swap"
    path.write_text(changed, encoding="ascii", newline="\n")
    _git(repository, "commit", "--quiet", "-am", "a template whose script says Fresh when stale")


def label_problems(page: str, built_at: str = BUILT_AT) -> list[str]:
    """The label the script reads: the build time in ms and the limit in hours."""
    found = []
    built = re.findall(r'data-built-ms="([^"]*)"', page)
    limit = re.findall(r'data-stale-hours="([^"]*)"', page)
    if built != [str(progress.seconds_of(built_at) * 1000)]:
        found.append(f"data-built-ms {built}: not the time of the build in ms")
    if limit != [str(progress.STALE_HOURS)]:
        found.append(f"data-stale-hours {limit}: not {progress.STALE_HOURS}")
    return found


def rule_problems(rule: Callable[[int, int], tuple[str, int]] = progress.freshness
                  ) -> list[str]:
    """The stale rule (progress.freshness, the script's arithmetic) at the hours around
    the limit."""
    built = progress.seconds_of(BUILT_AT) * 1000
    found = []
    for shown, after, word in AFTER_BUILD:
        said, hours = rule(built, built + after)
        if (said, hours) != (word, after // HOUR_MS):
            found.append(f"{shown} after the build: {said}, {hours} h; not {word}, "
                         f"{after // HOUR_MS} h")
    return found


def late_rule(built_ms: int, now_ms: int) -> tuple[str, int]:
    """The plant: the rule with a limit an hour late."""
    return progress.freshness(built_ms, now_ms, limit_hours=progress.STALE_HOURS + 1)


def node() -> str | None:
    """node on this machine: on GitHub's runners (pages.yml), not under WSL (no node)."""
    return shutil.which("node")


def run_freshness(page: str, after_ms: int, node_path: str) -> dict:
    """The page's script, run by node against a stand-in for the label, `after_ms`
    after the build; returns the label's text and class."""
    built = re.search(r'data-built-ms="([0-9]+)"', page)
    limit = re.search(r'data-stale-hours="([0-9]+)"', page)
    scripts = progress.inline_blocks(page, "script")
    if not (built and limit and scripts):
        return {"text": "", "cls": "", "error": "no label or no script"}
    now = int(built.group(1)) + after_ms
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
    for shown, after, word in AFTER_BUILD:
        seen = run_freshness(page, after, node_path)
        if not seen.get("text", "").startswith(word + ":") \
                or word.lower() not in str(seen.get("cls", "")).split():
            found.append(f"{shown} after the build: '{seen.get('text')}' "
                         f"{seen.get('error', '')}, not {word}")
    return found


def never_stale(page: str) -> str:
    """The plant: a script that never turns the label to stale."""
    return page.replace("var stale = age > limit * 3600000;", "var stale = false;")


def stale_command(argv: list[str]) -> int:
    """`python -m specfirst.progressgate stale PAGE`: the page's own script run by node at
    the times of AFTER_BUILD, and the plant (pages.yml, after the page is built). WSL has
    no node: there the gate holds the script to the template and the rule to the hours
    (page_check)."""
    if len(argv) != 1:
        print("usage: python -m specfirst.progressgate stale PAGE")
        return 2
    page = Path(argv[0]).read_text(encoding="ascii")
    node_path = node()
    if node_path is None:
        print("progressgate stale: no node on this machine")
        return 1
    found = stale_problems(page, node_path)
    for shown, after, _ in AFTER_BUILD:
        print(f"  {shown} after the build: {run_freshness(page, after, node_path)}")
    for problem in found:
        print(f"  {problem}")
    planted = stale_problems(never_stale(page), node_path)
    print(f"stale rule by node: {len(found)} problems; planted: a script that never says "
          f"stale: {'found' if planted else 'NOT FOUND'}")
    return 0 if not found and planted else 1


# -- the gate checks ----------------------------------------------------------------


def freshness_check(page: str, planted_page: str, out: Callable[[str], None]) -> bool:
    """Stale after 26 hours, without node: the page's script is the pinned one, its label
    holds the build time and the limit, and the rule holds at the hours around the limit;
    each with its plant (`planted_page`: built from a committed template whose script
    changed)."""
    ok = True
    for name, found, planted in (
            ("the script is the pinned one", script_problems(page),
             script_problems(planted_page)),
            ("the label", label_problems(page),
             label_problems(page.replace(f'data-stale-hours="{progress.STALE_HOURS}"',
                                         'data-stale-hours="2600"'))),
            ("the rule at " + ", ".join(s for s, _, _ in AFTER_BUILD), rule_problems(),
             rule_problems(late_rule))):
        out(f"  {name}: {len(found)} problems; planted: {len(planted)} found")
        for problem in found + [f"planted: {p}" for p in planted]:
            out(f"    {problem}")
        ok = ok and not found and bool(planted)
    return ok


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

        repository = repository_with_rounds(root, Path(scratch) / "template", [])
        with_template_script_changed(repository)
        planted = run_build(repository, Path(scratch) / "template-site", api=None)
        planted_page = (Path(scratch) / "template-site" / "index.html").read_text(
            encoding="ascii") if planted.returncode == 0 else ""
        out(f"  planted: a committed template whose script says Fresh when stale: build exit "
            f"{planted.returncode}")
        ok = freshness_check(page, planted_page, out) and planted.returncode == 0 and ok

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
    if argv[:1] == ["stale"]:
        return stale_command(argv[1:])
    if argv[:1] == ["demo"]:
        return demo_command(argv[1:])
    from specfirst.paths import repo_root

    root = repo_root()
    checks = {"workflow": workflow_check, "twice": twice_check, "rounds": rounds_check,
              "page": page_check, "nojs": nojs_check, "cards": cards_check,
              "contrast": contrast_check}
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
