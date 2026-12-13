"""The run record and its cost (PLAN.md section 9.2, cost; docs/decisions/ADR-010.md,
decisions 7 and 8).

`run.json` of a run says what ran on what, what it cost and whether that was
within its budget. Cost is read from the `result` event of the transcript:
tokens by kind and by model, turns, the time the API took; the harness
measures the wall time. Dollars are computed from the tokens with PRICES,
beside the CLI's own `total_cost_usd`. On the owner's subscription no money
is charged per token: the figure is what the run would cost on the API.

A record is a log of a run and may hold its wall time (rule R4 allows clocks
in logs). The files the scorer reads hold none.

Record version 2 (issues #46, #51 and #44; docs/decisions/ADR-031.md) adds to
version 1, which it changes in nothing else:

    units      {unit: hash} for every unit in the scope of the task
    core       the hash of the core-reader skill
    machine    the hash of the compiler and the machine (specfirst.harness.units)
    inputs     set         docs, person or extra (specfirst.harness.task)
               items       [{name, sha256}], sorted by name; none for `docs`
               selection   `<set>/<sorted names>`, or `docs`
               considered  {taken: {kind: n}, refused: {kind: n}}: every file of
                           the kit, by kind, as the allow list sorted it
               trace       {kit, gold, sealed, problems}: what the steps before
                           the run opened (specfirst.harness.trace)

Two scores pair only on equal unit, core and machine hashes, an equal
selection and an equal model (`units.pairing`).

Fields that read-3a adds to version 2, which change the meaning of none of the above
(issue #40; docs/decisions/ADR-038.md):

    provenance  {source, id}: where the answers a score is made of came from
                fresh     the model answered in this run (arm R through the CLI; an
                          answer of the API received now); id null
                replayed  a kept run scored again (src/specfirst/harness/kept/<run>):
                          the id is the kept run's name. Never written into a kept
                          run.json, which is bound by its bytes (ADR-017): computed when
                          the kept run is read (`provenance_of(record, kept=...)`)
                stored    the answer was taken from a store of calls by its key (the
                          cache of the API reader): the id is the call's key, the SHA-256
                          of the request
                none      no model text: arms S and C, the stub reader, a run of the API
                          that got no answer
                A record without the field, made before read-3a, reads as `unknown`, and
                is never counted as fresh.
    repeat      the number of a fresh repeat of the same task (0 by default)

A field that the amendment of K11 to K14 adds (docs/decisions/ADR-038.md), to the blocks
of `outputs` of every run `runs.run` makes (arms S, C and R; an API run's record has
none):

    records     the lines of the file that are JSON objects: what the scorer reads back
                of it; null when the file is missing or not UTF-8. A record without it,
                made before the amendment, shows only a missing file (`lines` null).

A field that the second amendment adds (ADR-038, K22), to the record of every run
`runs.run` makes:

    key_problems  the problems of the keys of out/decisions.jsonl: a key the task does
                  not ask for, a second record of a key (`outputs.key_problems`). A CLI
                  run of arm R with one has no score (`keys`). A record without it, made
                  before the amendment, reads as before.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import asdict, dataclass

RECORD = 2  # the version of the run record

# US dollars per million tokens, Claude API, as the claude-api reference of
# 2026-11-03 gives them: input, output, cache write 5 minutes, cache write 1 hour,
# cache read. Cache writes are 1.25 and 2 times the input price, a cache read a tenth.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 5.00, 8.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 2.50, 4.00, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.125, 0.20, 0.01),
    "claude-haiku-4-5": (1.00, 5.00, 1.25, 2.00, 0.10),
}
MODEL = "claude-opus-5-5"
KINDS = ("input", "output", "cache_write", "cache_read")  # tokens by kind


@dataclass(frozen=True)
class Budget:
    turns: int
    seconds: int
    usd: float


# ADR-010, decision 8.
BUDGETS = {
    "R": Budget(turns=100, seconds=45 * 60, usd=10.0),
    "S": Budget(turns=0, seconds=10 * 60, usd=0.0),
    "C": Budget(turns=0, seconds=10 * 60, usd=0.0),
    "probe": Budget(turns=10, seconds=10 * 60, usd=1.0),
}

# The owner's answer of 2026-12-06, through the base session (the review of std-2c2, F1):
# a dry run made to be kept is run with a cap of USD 5, set in the run; ADR-010's budget of
# arm R does not change, and the check of a kept run takes a cap at or below it.
KEPT_USD = 5.0


def kept_budget(arm: str) -> Budget:
    """The budget a run to be kept is made with: its arm's, its cap in USD at most
    KEPT_USD."""
    budget = BUDGETS[arm]
    return Budget(budget.turns, budget.seconds, min(budget.usd, KEPT_USD))


def price(model: str) -> tuple[float, ...] | None:
    """The prices of a model; an ID with a date suffix takes the ID it starts with."""
    for known in sorted(PRICES, key=len, reverse=True):
        if model == known or model.startswith(known + "-"):
            return PRICES[known]
    return None


def _number(usage: dict, *names: str) -> int:
    for name in names:
        value = usage.get(name)
        if isinstance(value, (int, float)):
            return int(value)
    return 0


def tokens_by_model(result: dict, asked: str = MODEL) -> dict[str, dict[str, int]]:
    """Tokens by model and kind from a `result` event. A CLI that names no model in
    `modelUsage` gives its `usage` to the model asked for."""
    found: dict[str, dict[str, int]] = {}
    for model, usage in sorted((result.get("modelUsage") or {}).items()):
        if isinstance(usage, dict):
            found[model] = {
                "input": _number(usage, "inputTokens", "input_tokens"),
                "output": _number(usage, "outputTokens", "output_tokens"),
                "cache_write": _number(usage, "cacheCreationInputTokens",
                                       "cache_creation_input_tokens"),
                "cache_read": _number(usage, "cacheReadInputTokens", "cache_read_input_tokens"),
            }
    usage = result.get("usage") or {}
    total = {"input": _number(usage, "input_tokens"), "output": _number(usage, "output_tokens"),
             "cache_write": _number(usage, "cache_creation_input_tokens"),
             "cache_read": _number(usage, "cache_read_input_tokens")}
    if not found and any(total.values()):
        found[asked] = total
    return found


def dollars(result: dict, asked: str = MODEL) -> tuple[float, list[str]]:
    """What the tokens of a run cost on the API, and the models without a price. A
    model's cache writes are split into one-hour and five-minute writes as `modelUsage`
    gives them; where it does not, they take the one-hour price when the run wrote any
    one-hour cache. Haiku 5.5 costs more above 100K tokens of prompt; that is not
    modelled (no run of read-2a uses it)."""
    usage = result.get("usage") or {}
    hour = _number(usage.get("cache_creation") or {}, "ephemeral_1h_input_tokens") > 0
    split = result.get("modelUsage") or {}
    total, unknown = 0.0, []
    for model, counts in tokens_by_model(result, asked).items():
        prices = price(model)
        if prices is None:
            if any(counts.values()):
                unknown.append(model)
            continue
        inp, out, write5, write1, read = prices
        given = split.get(model) if isinstance(split.get(model), dict) else {}
        if "cacheCreationEphemeral1hInputTokens" in given:
            one_hour = _number(given, "cacheCreationEphemeral1hInputTokens")
            writes = one_hour * write1 + (counts["cache_write"] - one_hour) * write5
        else:
            writes = counts["cache_write"] * (write1 if hour else write5)
        total += (counts["input"] * inp + counts["output"] * out + writes
                  + counts["cache_read"] * read) / 1_000_000
    return round(total, 6), unknown


def cost(result: dict | None, wall_seconds: float, asked: str = MODEL) -> dict:
    """The cost dimension of section 9.2 for a run, from its `result` event."""
    result = result or {}
    by_model = tokens_by_model(result, asked)
    usd, unknown = dollars(result, asked)
    totals = {kind: sum(counts[kind] for counts in by_model.values()) for kind in KINDS}
    return {
        "tokens": totals,
        "tokens_by_model": by_model,
        "turns": _number(result, "num_turns"),
        "wall_seconds": round(wall_seconds, 1),
        "api_seconds": round(_number(result, "duration_api_ms") / 1000, 1),
        "usd": usd,
        "usd_cli": result.get("total_cost_usd"),
        "unpriced_models": unknown,
    }


def priced(by_model: object) -> tuple[float, list[str]]:
    """What tokens by model and kind (`cost.tokens_by_model`) cost at PRICES, those of the
    checkout that reads them (rule R4: no clock), a cache write at the one-hour price, the
    dearer, since tokens by kind keep no split; and the models with tokens and no price
    (review of read-3a, third pass, K17 and K18; ADR-038, second amendment)."""
    total, unknown = 0.0, []
    for model, counts in sorted((by_model if isinstance(by_model, dict) else {}).items()):
        counts = counts if isinstance(counts, dict) else {}
        prices = price(str(model))
        if prices is None:
            if any(_number(counts, kind) for kind in KINDS):
                unknown.append(str(model))
            continue
        inp, out, _, write1, read = prices
        total += (_number(counts, "input") * inp + _number(counts, "output") * out
                  + _number(counts, "cache_write") * write1
                  + _number(counts, "cache_read") * read) / 1_000_000
    return round(total, 6), unknown


def transcript_tokens(lines: Iterable[str]) -> dict[str, dict[str, int]]:
    """Tokens by model and kind from the assistant events of a CLI's transcript (its
    lines, `outputs.split_lines`), each message once by its id: the events of one message
    carry its usage each, so a message takes the largest count of each kind its events
    give. A message with no id counts once for each event; one with no model counts as
    `MODEL` (review of read-3a, third pass, K17). A line that is not JSON, or decodes to
    something other than an object, is not an event (fourth pass, K24)."""
    by_id: dict[str, tuple[str, dict[str, int]]] = {}
    for number, line in enumerate(lines, start=1):
        try:
            event = json.loads(line)
        except (ValueError, RecursionError):  # K28, K32
            continue
        if not isinstance(event, dict):
            continue
        message = event.get("message")
        if not (event.get("type") == "assistant" and isinstance(message, dict)
                and isinstance(message.get("usage"), dict)):
            continue
        usage = message["usage"]
        counts = {"input": _number(usage, "input_tokens"),
                  "output": _number(usage, "output_tokens"),
                  "cache_write": _number(usage, "cache_creation_input_tokens"),
                  "cache_read": _number(usage, "cache_read_input_tokens")}
        key = f"id {message['id']}" if message.get("id") else f"line {number}"
        model, held = by_id.get(key, (str(message.get("model") or MODEL), dict.fromkeys(
            KINDS, 0)))
        by_id[key] = (model, {kind: max(held[kind], counts[kind]) for kind in KINDS})
    found: dict[str, dict[str, int]] = {}
    for model, counts in by_id.values():
        into = found.setdefault(model, dict.fromkeys(KINDS, 0))
        for kind in KINDS:
            into[kind] += counts[kind]
    return dict(sorted(found.items()))


FLOOR_USD = 1.0  # the least held for the next run under a cap (ADR-016, decision 7)
PROVENANCE = ("fresh", "replayed", "stored", "none")
UNKNOWN = "unknown"  # a record made before read-3a


def provenance(source: str, ident: str | None = None) -> dict:
    """The `provenance` of a run record (ADR-038, decision 4)."""
    if source not in PROVENANCE:
        raise ValueError(f"a provenance is one of {', '.join(PROVENANCE)}, not {source!r}")
    return {"source": source, "id": ident}


def provenance_of(made: dict, kept: str | None = None) -> dict:
    """Where the answers a record's score is made of came from: `replayed` with the kept
    run's name when the record is read from the store of kept runs, else what the record
    says; `unknown` for a record without the field, made before read-3a."""
    if kept is not None:
        return provenance("replayed", kept)
    given = made.get("provenance")
    if isinstance(given, dict) and given.get("source") in PROVENANCE:
        ident = given.get("id")
        return {"source": given["source"], "id": ident if isinstance(ident, str) else None}
    return {"source": UNKNOWN, "id": None}


# What a score of one run says after its provenance (PLAN.md 11.1, ADR-038): it is one
# draw, not the mean and the range of fresh runs that a claim between conditions reads.
SINGLE = "; a single run"


def provenance_text(given: dict) -> str:
    """A provenance in words, for a report line: `fresh`, `replayed R-task-...`, `stored
    <the first 12 characters of the call's key>`, `none`, `unknown`."""
    source = given.get("source") or UNKNOWN
    ident = given.get("id")
    if source == "stored" and isinstance(ident, str):
        return f"stored {ident[:12]}"
    if source == "replayed" and isinstance(ident, str):
        return f"replayed {ident}"
    if source == UNKNOWN:
        return "unknown (a record made before read-3a)"
    return str(source)


def budget_dict(budget: Budget) -> dict:
    return asdict(budget)


def unpriced_line(models: object) -> str | None:
    """The line of `over_budget` that names the models with no price, or None: the
    reason `unpriced` of a run (`runs.score_reasons`; ADR-038, amendment of K11 to K14)."""
    if not models or not isinstance(models, list):
        return None
    return f"no price for {', '.join(str(model) for model in models)}"


def over_budget(record: dict) -> list[str]:
    """Why a run record is not a run that ended within its budget."""
    found = []
    budget = record.get("budget") or {}
    spent = record.get("cost") or {}
    end = record.get("end") or {}
    if not end.get("result"):
        found.append("the reader did not end with a result event")
    if end.get("is_error"):
        found.append(f"the reader ended with an error: {end.get('message')}")
    if end.get("stopped"):
        found.append("the harness stopped the reader at its time limit")
    unpriced = unpriced_line(spent.get("unpriced_models"))
    if unpriced:
        found.append(unpriced)
    for name, limit, have in (("turns", budget.get("turns"), spent.get("turns")),
                              ("seconds", budget.get("seconds"), spent.get("wall_seconds")),
                              ("usd", budget.get("usd"), spent.get("usd"))):
        if not isinstance(limit, (int, float)) or not isinstance(have, (int, float)):
            found.append(f"{name}: no limit or no figure in the record")
        elif have > limit:
            found.append(f"{name}: {have} is over the budget of {limit}")
    return found
