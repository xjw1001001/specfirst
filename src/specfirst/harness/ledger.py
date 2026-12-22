"""The cost ledger of a round of API runs (issue #53, item 5; docs/decisions/ADR-037.md;
ADR-016, decision 7, extended).

A round is a named list of runs of the API reader (specfirst.harness.api) under one
cap in US dollars: each kit under each condition, as many fresh repeats as asked,
repeat by repeat (every kit and condition has its repeat r before any has its repeat
r + 1, so a cap that stops the round leaves whole repeats; ADR-038). Its ledger
(version 2) is a function of the records of its runs:

    answered    the runs that are scored, by the provenance of their answer (issue #40):
                fresh (the API answered now) and stored (the cache answered)
    failed      the runs that are not scored, by kind of failure; a refusal is one of the
                kinds. A record that names no failure and does not show every answer read
                back (only a record not written by `api.run`) counts as `not_read_back`
    scored      the runs `api.no_score` gives no reason for, k of the n planned; a run
                whose output files have a problem other than a second record of a key or
                a key the task does not ask is scored (ADR-037, decision 15)
    not_started the runs the round did not start, each with its reason
    calls       HTTP requests sent (live), answers taken from the cache (stored),
                retries
    tokens, usd what the round spent now; `usd_recorded` is what its answers cost
                when they were made, so a replay shows 0 spent and the same recorded

A failed run holds its place: it is in `runs` and in the denominator of `scored`,
and it is never scored as a run that wrote nothing. `problems` holds a ledger
against the run records: every figure is computed again and compared.

A live round has a cap, and there is no default. A run that would call the API
starts only while what the round spent, plus the largest of twice its dearest run,
the bound of the request and USD 1, stays at or below the cap: ADR-016's rule, for
every repeat (ADR-038).

    <runs>/<round>/<kit>-<condition>-r<repeat>/     the runs (specfirst.harness.api.run)
    <runs>/<round>/ledger.json          the ledger

A round on kits of the gate seed may be kept: `keep` copies its ledger to
<store>/rounds/<round>.json, beside the cache entries of its answers. `replay_store`
gives every kept round's outputs again from the cache, byte for byte, without a kit
and without a call; an answer missing from the cache is a failure.
"""

from __future__ import annotations

import json
import re
import time
from collections import Counter
from collections.abc import Callable, Iterable
from pathlib import Path

from specfirst import importing
from specfirst.compile import catalog as catalogs
from specfirst.gen import kits as genkits
from specfirst.harness import api, record
from specfirst.machine.canonical import content_hash, sha256_bytes

LEDGER = 2  # 2: answered {fresh, stored}, calls {live, stored, retries}, provenance (ADR-038)
LEDGER_JSON = "ledger.json"
ROUNDS = "rounds"
TOKENS = ("input", "output", "cache_write", "cache_read")
CALLS = ("live", "stored", "retries")
FLOOR_USD = 1.0
# After one of these every later run of the round fails the same way: the round stops.
STOPS = ("spend_limit", "no_key", "authentication", "billing", "permission")
# A spend limit of the organization or the workspace arrives as an HTTP 400 with no
# code of its own (the provider's "Claude API errors"): `invalid_request`, which one
# kit's request may also get. Two in a row stop the round.
REPEATED = "invalid_request"
IN_A_ROW = 2
SUMS = ("label", "planned", "runs", "answered", "failed", "failures", "refusals", "scored",
        "calls", "tokens", "usd", "usd_recorded", "over_cap")
# A run not scored whose record names no failure: only a record that `api.run` did not
# write gets there (`api.no_score`: an answer not read back without a failure).
NOT_READ_BACK = "not_read_back"
# A round's name is a plain file name: a slash would keep it where the replay does not
# look, and `..` outside `rounds/` (the second review of read-2c, G5).
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


class LedgerError(RuntimeError):
    """A round cannot start as asked, or a kept round is not what it must be."""


def name_problem(name: object) -> str | None:
    """Why a round may not have this name."""
    if not isinstance(name, str) or not NAME.fullmatch(name):
        return (f"the round name {name!r} is not a plain file name (a letter or a digit, then "
                "letters, digits, '.', '_' or '-'): a round kept under it would not be "
                "where the replay looks")
    return None


def entry(made: dict) -> dict:
    """The line of a run in the ledger of its round, from its record."""
    failure = made.get("failure")
    cost = made.get("cost") or {}
    api_block = made.get("api") or {}
    return {
        "run": made.get("run"),
        "kit": (made.get("kit") or {}).get("id"),
        "catalog": (made.get("kit") or {}).get("catalog"),
        "documents": list((made.get("task") or {}).get("documents") or []),
        "condition": made.get("condition"),
        "repeat": made.get("repeat"),
        "provenance": record.provenance_of(made),
        "answer_mode": api_block.get("answer_mode"),
        "requests": list(api_block.get("request_sha256") or []),
        "failure": failure["kind"] if failure else None,
        "scored": api.no_score(made) is None,  # never a run the scorer would fill with defaults
        "usd": cost.get("usd", 0.0),
        "usd_recorded": made.get("usd_recorded", 0.0),
        "tokens": {kind: int((cost.get("tokens") or {}).get(kind, 0)) for kind in TOKENS},
        "calls": {kind: int((made.get("calls") or {}).get(kind, 0)) for kind in CALLS},
        "outputs": {name: line.get("sha256")
                    for name, line in sorted((made.get("outputs") or {}).items())},
    }


def _sums(cap_usd: float | None, entries: list[dict], skipped: list[dict]) -> dict:
    answered = [item for item in entries if item["scored"]]
    failed = [item for item in entries if not item["scored"]]
    calls = {kind: sum(item["calls"][kind] for item in entries) for kind in CALLS}
    usd = round(sum(item["usd"] for item in entries), 6)
    if calls["live"] == 0:
        label = "stored_only"
    elif calls["stored"] == 0:
        label = "live"
    else:
        label = "mixed"
    sources = Counter((item.get("provenance") or {}).get("source") for item in answered)
    failures = Counter(item["failure"] or NOT_READ_BACK for item in failed)
    return {
        "label": label,
        "planned": len(entries) + len(skipped),
        "runs": len(entries),
        "answered": {"fresh": sources.get("fresh", 0), "stored": sources.get("stored", 0)},
        "failed": len(failed),
        "failures": dict(sorted(failures.items())),
        "refusals": failures.get("refusal", 0),
        "scored": len(answered),
        "calls": calls,
        "tokens": {kind: sum(item["tokens"][kind] for item in entries) for kind in TOKENS},
        "usd": usd,
        "usd_recorded": round(sum(item["usd_recorded"] for item in entries), 6),
        "over_cap": cap_usd is not None and usd > cap_usd,
    }


def summary(name: str, cap_usd: float | None, records: Iterable[dict],
            skipped: Iterable[dict] = ()) -> dict:
    """The ledger of a round: its sums and one entry per run, in the order of the runs."""
    entries = [entry(made) for made in records]
    skipped = [dict(item) for item in skipped]
    return {"ledger": LEDGER, "round": name, "cap_usd": cap_usd,
            **_sums(cap_usd, entries, skipped), "not_started": skipped, "entries": entries}


def problems(ledger: dict, records: Iterable[dict]) -> list[str]:
    """Why a ledger is not the ledger of these run records: a run without its entry, an
    entry that is not its run's, a sum that is not the sum, a round over its cap, or a
    round that called the API without a cap."""
    records = list(records)
    found = []
    entries = ledger.get("entries") or []
    again = [entry(made) for made in records]
    if len(entries) != len(again):
        found.append(f"the ledger has {len(entries)} entries, the round has {len(again)} run "
                     "records: every run holds its place, a failed one too")
    by_run = {item.get("run"): item for item in entries if isinstance(item, dict)}
    for item in again:
        held = by_run.get(item["run"])
        if held is None:
            found.append(f"{item['run']}: no entry in the ledger"
                         + (f" (a failed run: {item['failure']})" if item["failure"] else ""))
            continue
        found += [f"{item['run']}: {key}: the ledger says {json.dumps(held.get(key))}, the "
                  f"run record gives {json.dumps(value)}"
                  for key, value in item.items() if held.get(key) != value]
    sums = _sums(ledger.get("cap_usd"), again, list(ledger.get("not_started") or []))
    found += [f"{key}: the ledger says {json.dumps(ledger.get(key))}, the run records give "
              f"{json.dumps(value)}" for key, value in sums.items() if ledger.get(key) != value]
    if sums["over_cap"]:
        found.append(f"the round spent USD {sums['usd']:.2f}, over its cap of "
                     f"USD {ledger.get('cap_usd'):.2f}")
    if sums["calls"]["live"] and ledger.get("cap_usd") is None:
        found.append("the round called the API and has no cap")
    return found


def may_start(cap_usd: float, spent: float, dearest: float, bound: float | None) -> str | None:
    """Why a run that would call the API may not start (ADR-016, decision 7, with the
    bound of the request added)."""
    if bound is None:
        return "the request has no bound: its model has no price"
    reserve = max(2 * dearest, bound, FLOOR_USD)
    # Rounded: 2.1 + 1.8 is 3.9000000000000004, and a run that fits to the cent starts.
    if round(spent + reserve, 6) > cap_usd:
        return (f"USD {spent:.2f} spent, and USD {reserve:.2f} held for the next run (the "
                f"largest of twice the dearest run, the bound of the request and USD "
                f"{FLOOR_USD:.0f}), would pass the cap of USD {cap_usd:.2f}")
    return None


def run_round(root: Path, kit_dirs: Iterable[Path], tasks_dir: Path, runs_dir: Path,
              cache: api.Cache, name: str, mode: str = "replay", cap_usd: float | None = None,
              policy: api.Policy | None = None, transport: api.Transport | None = None,
              stage: str = "C", condition: str = "notes", model: str = record.MODEL,
              repeat: int = 0, env: dict[str, str] | None = None,
              sleep: Callable[[float], None] = time.sleep,
              clock: Callable[[], float] = time.monotonic,
              conditions: Iterable[str] | None = None,
              repeats: int = 1) -> tuple[dict, list[api.ApiRun]]:
    """Run a round: one run of the API reader per kit, condition (`conditions`, else
    `condition`) and repeat (`repeats` of them, numbered from `repeat`), repeat by
    repeat, and its ledger."""
    refused = name_problem(name)
    if refused:
        raise LedgerError(refused)
    if mode == "live" and cap_usd is None:
        raise LedgerError("a live round needs a cap in US dollars: there is no default")
    conditions = list(conditions) if conditions is not None else [condition]
    if not conditions or len(set(conditions)) != len(conditions):
        raise LedgerError(f"the conditions of a round are named once each, not {conditions}")
    if repeats < 1 or repeat < 0:
        raise LedgerError(f"a round has one repeat or more, numbered from 0 or more, not "
                          f"{repeats} from {repeat}")
    policy = policy or api.Policy()
    folder = runs_dir / name
    kit_dirs = list(kit_dirs)
    refused = next(filter(None, map(importing.no_gold, kit_dirs)), None)
    if refused:
        raise LedgerError(refused)
    kit_ids = [genkits.read_manifest(kit_dir)["id"] for kit_dir in kit_dirs]
    made: list[api.ApiRun] = []
    skipped: list[dict] = []
    stopped = None
    plan = [(number, named, kit_dir, kit_id) for number in range(repeat, repeat + repeats)
            for named in conditions for kit_dir, kit_id in zip(kit_dirs, kit_ids, strict=True)]
    for number, named, kit_dir, kit_id in plan:
        place = {"kit": kit_id, "condition": named, "repeat": number}
        if stopped is None and mode == "live":
            look = api.preview(root, kit_dir, tasks_dir, cache, stage, named, model, number,
                               policy.fallback)
            if not look["cached"]:
                assert cap_usd is not None
                spent = sum(run.record["cost"]["usd"] for run in made)
                dearest = max((run.record["usd_recorded"] for run in made), default=0.0)
                refused = may_start(cap_usd, spent, dearest, look["bound_usd"])
                if refused:
                    # The first refusal stops the round: a later run of a smaller bound
                    # would start after it, and the round would not hold whole repeats
                    # (review of read-3a, K5).
                    skipped.append({**place, "reason": refused})
                    stopped = (f"the round stopped at {kit_id}-{named}-r{number}, which the "
                               f"cap refused: {refused}")
                    continue
        if stopped is not None:
            skipped.append({**place, "reason": stopped})
            continue
        run = api.run(root, kit_dir, tasks_dir, folder, cache, mode, stage, named, model,
                      number, policy, transport, None, env, f"{kit_id}-{named}-r{number}",
                      sleep, clock)
        made.append(run)
        if run.failure in STOPS:
            stopped = (f"the round stopped at {run.record['run']}: {run.failure} holds for "
                       "every later run")
        elif len(made) >= IN_A_ROW and all(m.failure == REPEATED for m in made[-IN_A_ROW:]):
            stopped = (f"the round stopped at {run.record['run']}: {IN_A_ROW} runs in a row "
                       f"failed with {REPEATED}, which a spend limit of the organization or "
                       "the workspace also gives")
        elif run.failure and policy.stop:
            stopped = (f"the round stopped at its first failed run, {run.record['run']} "
                       f"({run.failure}), as its setting says")
    ledger = summary(name, cap_usd, [run.record for run in made], skipped)
    write(folder / LEDGER_JSON, ledger)
    return ledger, made


def write(path: Path, ledger: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(ledger, indent=1, sort_keys=True, ensure_ascii=True)
                      + "\n").encode("ascii"))


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="ascii"))


def records_of(folder: Path) -> list[dict]:
    """The records of the runs of a round folder, in the order of the ledger's entries
    when there is one, else by name."""
    found = {path.parent.name: api.read_record(path.parent)
             for path in sorted(folder.glob(f"*/{api.RUN_JSON}"))}
    order = []
    if (folder / LEDGER_JSON).is_file():
        order = [item.get("run") for item in read(folder / LEDGER_JSON).get("entries") or []]
    return ([found[name] for name in order if name in found]
            + [made for name, made in found.items() if name not in order])


def lines(ledger: dict) -> list[str]:
    """What a ledger says, in words."""
    kinds = ", ".join(f"{kind} {count}" for kind, count in ledger["failures"].items())
    cap = (f" of a cap of USD {ledger['cap_usd']:.2f}" if ledger["cap_usd"] is not None
           else ", no cap")
    found = [
        f"round {ledger['round']} ({ledger['label']}): fresh {ledger['answered']['fresh']}, "
        f"stored {ledger['answered']['stored']}, failed {ledger['failed']}"
        + (f" ({kinds})" if kinds else "")
        + f", scored {ledger['scored']} of {ledger['planned']} runs, USD {ledger['usd']:.2f}"
        + cap,
        f"calls: {ledger['calls']['live']} live, {ledger['calls']['stored']} stored, "
        f"{ledger['calls']['retries']} retries; refusals {ledger['refusals']}; USD "
        f"{ledger['usd_recorded']:.2f} recorded for the answers",
        "tokens: " + ", ".join(f"{kind} {ledger['tokens'][kind]}" for kind in TOKENS),
    ]
    found += [f"failed: {item['run']}: {item['failure']} (no score)"
              for item in ledger["entries"] if item["failure"]]
    found += [f"not scored: {item['run']}: {NOT_READ_BACK} (its record names no failure and "
              "does not show every answer read back)"
              for item in ledger["entries"] if not item["failure"] and not item["scored"]]
    found += [f"not started: {item['kit']}"
              + (f" ({item['condition']}, repeat {item['repeat']})" if "condition" in item else "")
              + f": {item['reason']}" for item in ledger["not_started"]]
    return found


# ---- a kept round ----------------------------------------------------------------------------


def keep(ledger: dict, store: Path, kit_dirs: Iterable[Path]) -> Path:
    """Copy the ledger of a round to the store that holds the cache of its answers. Only
    a round on kits whose answers may be public, and never a second round of a name."""
    named = name_problem(ledger.get("round"))
    if named:
        raise LedgerError(named)
    refused = [reason for reason in (api.Cache(store).refused(kit) for kit in kit_dirs)
               if reason]
    if refused:
        raise LedgerError(refused[0])
    path = kept_path(store, ledger["round"])
    if path.exists():
        raise LedgerError(f"{path}: a kept round is never written again")
    write(path, ledger)
    return path


def kept_path(store: Path, name: str) -> Path:
    """Where the ledger of a kept round of this name is, or would be."""
    return store / ROUNDS / f"{name}.json"


def _kept_problems(ledger: dict) -> list[str]:
    """Why a kept ledger is not whole: entries missing, a run marked scored with a
    failure or not scored without one, or sums that are not the sums of its entries."""
    entries = [item for item in ledger.get("entries") or [] if isinstance(item, dict)]
    found = []
    if ledger.get("ledger") != LEDGER:
        found.append(f"a ledger of version {ledger.get('ledger')}, not {LEDGER}")
    if len(entries) != ledger.get("runs"):
        found.append(f"{len(entries)} entries, and the ledger says {ledger.get('runs')} runs")
    for item in entries:
        if bool(item.get("scored")) == bool(item.get("failure")):
            found.append(f"{item.get('run')}: scored {item.get('scored')} with the failure "
                         f"{item.get('failure')}")
    try:
        sums = _sums(ledger.get("cap_usd"), entries, list(ledger.get("not_started") or []))
    except (KeyError, TypeError) as error:
        return [*found, f"an entry is not an entry of a ledger: {error!r}"]
    found += [f"{key}: the ledger says {json.dumps(ledger.get(key))}, its entries give "
              f"{json.dumps(value)}" for key, value in sums.items() if ledger.get(key) != value]
    return found


def replay_store(root: Path, store: Path) -> tuple[list[str], bool]:
    """Give the outputs of every kept round again from the cache, and say whether each is
    the output its ledger names, byte for byte. No kit is needed and nothing is sent."""
    found: list[str] = []
    good = True
    cache = api.Cache(store)
    paths = sorted((store / ROUNDS).glob("*.json")) if (store / ROUNDS).is_dir() else []
    if not paths:
        return [f"no kept round in {store}: nothing to replay"], True
    for path in paths:
        ledger = read(path)
        same = 0
        whole = _kept_problems(ledger)
        if whole:
            found += [f"{path.name}: not whole: {problem}" for problem in whole]
            good = False
        for item in ledger.get("entries") or []:
            if not item.get("scored"):
                continue
            key = (item.get("requests") or [""])[-1]
            entry_path = cache.path(key)
            if not entry_path.is_file():
                found.append(f"{path.name}: {item.get('run')}: cache miss: no answer to the "
                             f"request {key}")
                good = False
                continue
            held = json.loads(entry_path.read_text(encoding="ascii"))
            if (held.get("key") != key or content_hash(held.get("request")) != key
                    or content_hash(held.get("response")) != held.get("response_sha256")):
                found.append(f"{path.name}: {item.get('run')}: the cache entry {key} is not "
                             "the answer to the request of its name")
                good = False
                continue
            catalog = catalogs.load(catalogs.default_dir(root, item.get("catalog")))
            files = api.replayed_files(held["response"], catalog, item.get("documents") or [])
            differ = [name for name, data in sorted(files.items())
                      if sha256_bytes(data) != (item.get("outputs") or {}).get(name)]
            if differ:
                found.append(f"{path.name}: {item.get('run')}: not the bytes the ledger "
                             f"names: {', '.join(differ)}")
                good = False
            else:
                same += 1
        marked = sum(1 for item in ledger.get("entries") or [] if item.get("scored"))
        if not same == marked == ledger.get("scored"):
            found.append(f"{path.name}: {same} outputs given again, {marked} entries marked "
                         f"scored, and the ledger says {ledger.get('scored')} scored")
            good = False
        found.append(f"{path.name}: {same} of {ledger.get('scored')} outputs byte-identical, "
                     f"{ledger.get('failed')} failed runs kept as failures, nothing sent")
    return found, good
