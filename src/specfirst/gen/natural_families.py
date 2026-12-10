"""Phrasing families written by a model: rewrites of the statement templates of the catalog
(gen-3b; docs/decisions/ADR-049.md).

gen-3a rewrote each rendered statement of the kits of one seed (`specfirst.gen.natural`).
A kit of another seed states statements that store lacks. Here the model rewrites each
statement template of the catalog instead (one per entry and alternative), keeping its slots
as `{name}` and its output as `{output}`; a kit renders the accepted rewrite with the value of
its own decision, as the catalog's phrasing families are rendered. The store then covers
every seed and holds no statement of any kit.

Families (decision 3 of ADR-049):

    m1   reworded, the rules of gen-3a
    m2   moved further from the standard form
    h1   held out for the exam (PLAN.md section 6.7): only a sealed kit uses it

The two checks of section 6.6, for a template (decision 2):

    slots      the rewrite uses every slot once and the output once where the entry has
               one; rendered with probe values, it keeps every token of the statement
               (`natural.slot_problems`); a kit's paragraph passes the same check with
               the kit's own values
    read-back  a verifier with a fresh context reads the rewrite rendered with probe
               values (every number distinct, so that two exchanged slots show) and
               gives the alternative, the value of each of its slots, and whether the
               paragraph states the rule exactly (nothing added, nothing left out)

Store: `<store>/families/<family>.jsonl`, one record per template, append only. The gate
never calls a model: it renders, runs the slot check again, and holds the recorded
read-back of exactly the accepted text (by its hash) against gold.
"""

from __future__ import annotations

import dataclasses
import difflib
import hashlib
import re

from specfirst.compile import catalog as catalogs
from specfirst.compile.slots import SCALARS, SlotError, render_value
from specfirst.compile.standard_form import StandardForm, StandardFormError, compile_template
from specfirst.gen import natural
from specfirst.gen.rng import Stream

FAMILIES = ("m1", "m2", "h1")
OPEN = ("m1", "m2")  # the families of train, dev and test kits
HELD_OUT = "h1"  # the family of sealed kits only (PLAN.md section 6.7)
# The phrasing of the catalog that follows three failed rewrites of a family.
FALLBACK = {"m1": "plain", "m2": "formal", "h1": "brief"}
MAX_LIKENESS_MEDIAN = 0.75  # the median likeness to the standard form of m2 and h1, at most

# What every rewriter is told; then the rules of its family. The briefs of the families are
# a wording choice, per recommendation, pending SME review (ADR-049, decision 3).
COMMON_RULES = (
    "Each item is the template of one statement of a clinical study protocol or statistical "
    "analysis plan. Write one paragraph per item: one to three sentences in the voice of such "
    "a document.",
    "Keep every placeholder in curly braces, such as {days} or {output}, exactly once and "
    "spelled exactly as given; a script puts the value in its place. {output} names a table, "
    "for example 'the demographics table'. A list or a map is put in as written in the "
    "example, so write the placeholder where the whole list may stand.",
    "Keep every number, variable name (such as DM.ARMCD), quoted value and word in capitals "
    "of the template exactly as written. Do not write any other number or word in capitals.",
    "Say the same rule and nothing else: add no rule, no condition, no exception, no example, "
    "no value and no reason, and leave nothing of the rule out. Do not mention a standard "
    "form, a catalog, a template or a placeholder.",
    "One line of plain ASCII text: no line breaks, no Markdown, no brackets around a "
    "placeholder other than its curly braces, no curly quotes, no dashes other than the ASCII "
    "hyphen.",
)
FAMILY_RULES = {
    "m1": ("Reword freely: change the sentence structure and the ordinary words; the meaning "
           "must stay exactly the same. Use the future or the present tense.",),
    "m2": ("Move well away from the wording of the template: build the sentence another way "
           "(start from another part of the rule, turn a clause into a sentence of its own, "
           "active for passive or passive for active), and replace its ordinary words with "
           "others of the same meaning. Placeholders may stand in another order than in the "
           "template where the meaning allows. The meaning must stay exactly the same.",),
    "h1": ("Write as the analysis plan of another sponsor would, in a register of its own: "
           "name the concept first and then define it (for example 'Treatment-emergent "
           "period: ...' or 'For the analysis, X is defined as ...'), in the present tense, "
           "without 'will', and with other ordinary words than the template's. Placeholders "
           "may stand in another order than in the template where the meaning allows. The "
           "meaning must stay exactly the same.",),
}
READBACK_RULES = (
    "For each item, read the paragraph alone and pick the one alternative whose rule the "
    "paragraph states for the question, by its id. Values in angle brackets in a rule may be "
    f"any value. If the paragraph states none of them, or more than one, answer '{natural.NONE}'.",
    "For the alternative you picked, give in `values` the value of each of its slots (the "
    "names in angle brackets) as the paragraph states it: a list of texts, as `give` says "
    "(for a list, its items in the paragraph's order; for a map or table, each field of each "
    "row in order). Copy the values as they stand, without quotation marks. Give {} when the "
    "alternative has no slot.",
    "Set `exact` to true when the paragraph states the rule of the alternative you picked, "
    "with those values, and nothing else; false when it adds anything (a condition, an "
    "exception, a qualifier of a value, another rule) or leaves out part of the rule.",
    "For each filler item, list the questions (by their text) whose answer the paragraph "
    "states, or an empty list.",
    "Judge from the text only; do not read any other file.",
)


class FamilyError(ValueError):
    """A rewrite or a file of the loop cannot be used."""


# ---- templates ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class Template:
    entry: str
    alternative: str
    statement: str  # the template of the catalog, with {output} and {slot}
    unit: str  # the unit its probe rendering names (the entry's first)

    @property
    def key(self) -> str:
        """The key of a template: its entry, alternative and text. A later catalog that keeps
        all three keeps its rewrites."""
        text = f"{self.entry}\n{self.alternative}\n{self.statement}"
        return hashlib.sha256(text.encode("ascii")).hexdigest()[:16]


def templates(catalog: catalogs.Catalog, units: tuple[str, ...] | None = None) -> list[Template]:
    """The statement templates of the entries that answer any of `units` (all: None)."""
    found = []
    for entry in catalog.entries.values():
        mine = [unit for unit in entry.units if units is None or unit in units]
        if not mine:
            continue
        found += [Template(entry.id, alternative.id, alternative.statement, mine[0])
                  for alternative in entry.alternatives]
    return found


def template_of(catalog: catalogs.Catalog, entry_id: str, rule: str) -> Template:
    entry = catalog.entries[entry_id]
    return Template(entry_id, rule, entry.alternative(rule).statement, entry.units[0])


def _numbers_of_text(statement: str) -> set[str]:
    return set(natural._numbers(re.sub(r"\{[a-z_]+\}", " ", statement)))


def probe_value(catalog: catalogs.Catalog, template: Template) -> dict:
    """A value of the template for its read-back: the slots' examples, with every number
    distinct from the other numbers of the statement, so that two slots exchanged in a
    rewrite read back as other values."""
    entry = catalog.entries[template.entry]
    alternative = entry.alternative(template.alternative)
    form = StandardForm(catalog)
    used = _numbers_of_text(template.statement)
    value: dict = {"rule": template.alternative}
    for slot in alternative.slots:
        numeric = (slot.item_type or slot.type) in ("int", "number")
        options = list(slot.examples)
        if numeric and slot.type in SCALARS:
            low = int(slot.minimum) if slot.minimum is not None else 0
            high = int(slot.maximum) if slot.maximum is not None else low + 99
            options += list(range(low, min(high, low + 99) + 1))
        chosen = None
        for option in options:
            scalars = natural._scalars(slot, option)
            if numeric and used & set(scalars):
                continue
            try:
                render_value(slot, option)
            except SlotError:
                continue
            chosen = option
            break
        if chosen is None:
            chosen = slot.examples[0]
        value[slot.name] = chosen
        if numeric:
            used |= set(natural._scalars(slot, chosen))
    form.check_value(template.entry, template.unit, value)
    return value


def render(catalog: catalogs.Catalog, entry_id: str, unit: str, value: dict, text: str) -> str:
    """A rewrite of a template with the value of a decision put in: slots in their canonical
    form, `{output}` as the unit's phrase; a paragraph that starts with it is capitalized."""
    alternative = StandardForm(catalog).check_value(entry_id, unit, value)
    template = compile_template(dataclasses.replace(alternative, statement=text))
    parts = []
    for kind, token in template.tokens:
        if kind == "text":
            parts.append(token)
        elif kind == "output":
            parts.append(catalog.units[unit].phrase)
        else:
            parts.append(render_value(token, value[token.name]))
    found = "".join(parts)
    return found[:1].upper() + found[1:] if found[:1].islower() else found


def rewrite_problems(catalog: catalogs.Catalog, template: Template, text: str) -> list[str]:
    """Why a rewrite of a template is not usable (empty: it is): its placeholders, and the
    slot check of its rendering with probe values."""
    entry = catalog.entries[template.entry]
    alternative = entry.alternative(template.alternative)
    if not text or not text.strip():
        return ["the paragraph is empty"]
    try:
        compiled = compile_template(dataclasses.replace(alternative, statement=text))
    except StandardFormError as error:
        return [f"placeholders: {error}"]
    problems = []
    used = compiled.slot_names
    for slot in alternative.slots:
        if used.count(slot.name) != 1:
            problems.append(f"placeholders: {{{slot.name}}} stands {used.count(slot.name)} "
                            "times, not once")
    outputs = sum(1 for kind, _ in compiled.tokens if kind == "output")
    if outputs != (1 if entry.per_family else 0):
        problems.append(f"placeholders: {{output}} stands {outputs} times, not "
                        f"{1 if entry.per_family else 0}")
    if problems:
        return problems
    value = probe_value(catalog, template)
    try:
        rendered = render(catalog, template.entry, template.unit, value, text)
    except (StandardFormError, SlotError) as error:
        return [f"placeholders: {error}"]
    return natural.slot_problems(rendered, natural.token_groups(catalog, template.entry,
                                                                template.unit, value))


def likeness(catalog: catalogs.Catalog, template: Template, text: str) -> float:
    """How close a rewrite stays to the standard form: the ratio of difflib of the two
    renderings with probe values (1.0: the same text)."""
    value = probe_value(catalog, template)
    standard = StandardForm(catalog).render(template.entry, template.unit, value)
    mine = render(catalog, template.entry, template.unit, value, text)
    return round(difflib.SequenceMatcher(None, standard.lower(), mine.lower()).ratio(), 4)


# ---- the store -----------------------------------------------------------------------------


def records(store: natural.Store, family: str) -> dict[str, dict]:
    if family not in FAMILIES:
        raise FamilyError(f"a family is one of {', '.join(FAMILIES)}, not '{family}'")
    return store.families.setdefault(family, {})


def accepted(store: natural.Store, family: str, template: Template) -> dict | None:
    """The accepted attempt of a template in a family, or None."""
    record = store.families.get(family, {}).get(template.key)
    if not record or not record.get("accepted"):
        return None
    return record["attempts"][record["accepted"] - 1]


def families_of(split: str | None) -> tuple[str, ...]:
    """The families a kit of a split draws from: a sealed kit the held-out family, any other
    kit the open families."""
    return (HELD_OUT,) if split == "sealed" else OPEN


def choose(store: natural.Store, template: Template, split: str | None,
           stream: Stream) -> str | None:
    """The family of one statement of a kit: drawn by the kit's stream among the families of
    its split that have an accepted rewrite of the template; None when none has."""
    found = [family for family in families_of(split) if accepted(store, family, template)]
    return stream.choice(found) if found else None


# ---- the loop: requests and answers -------------------------------------------------------


def _waiting(store: natural.Store, record: dict) -> bool:
    """An attempt passed its slot check and waits for its read-back."""
    return any(not attempt["slots"] and not store.readbacks(attempt)
               for attempt in record["attempts"])


def _part(key: str, part: tuple[int, int] | None) -> bool:
    """Whether an item belongs to part i of n (deterministic, by its key)."""
    return part is None or int(hashlib.sha256(key.encode("ascii")).hexdigest(), 16) % part[1] \
        == part[0]


def _slot_notes(catalog: catalogs.Catalog, template: Template) -> list[dict]:
    alternative = catalog.entries[template.entry].alternative(template.alternative)
    value = probe_value(catalog, template)
    return [{"name": slot.name, "example": render_value(slot, value[slot.name])}
            for slot in alternative.slots]


def rewrite_request(catalog: catalogs.Catalog, store: natural.Store, family: str,
                    wanted: list[Template], part: tuple[int, int] | None = None) -> dict:
    """The request of a rewriter of one family: the templates that need a rewrite."""
    mine = records(store, family)
    items = []
    for template in sorted(wanted, key=lambda one: one.key):
        record = mine.get(template.key)
        if record and (record.get("accepted") or store.failed(record) >= natural.MAX_FAILED
                       or _waiting(store, record)):
            continue
        if not _part(template.key, part):
            continue
        alternative = catalog.entries[template.entry].alternative(template.alternative)
        items.append({"key": template.key, "template": template.statement,
                      "slots": _slot_notes(catalog, template),
                      **({"meaning": " ".join(alternative.definition.split())}
                         if alternative.definition else {})})
    return {"family": family, "rules": [*COMMON_RULES, *FAMILY_RULES[family]], "items": items,
            "answer": {"items": [{"key": "<key>", "text": "<paragraph with its placeholders>"}]}}


def propose(catalog: catalogs.Catalog, store: natural.Store, family: str,
            wanted: list[Template], answer: dict, call: str) -> list[str]:
    """Store the rewrites a rewriter wrote, each with the problems of its slot check."""
    mine = records(store, family)
    by_key = {template.key: template for template in wanted}
    lines = []
    for item in answer.get("items") or []:
        key, text = str(item.get("key")), str(item.get("text") or "")
        if key not in by_key:
            lines.append(f"{key}: not a template of the request; ignored")
            continue
        template = by_key[key]
        record = mine.setdefault(key, {
            "key": key, "family": family, "entry": template.entry,
            "alternative": template.alternative, "statement": template.statement,
            "unit": template.unit, "probe": probe_value(catalog, template), "attempts": [],
            "accepted": None})
        if record.get("accepted") or store.failed(record) >= natural.MAX_FAILED:
            lines.append(f"{key}: accepted or given up already; ignored")
            continue
        if _waiting(store, record):
            lines.append(f"{key}: an attempt waits for its read-back; ignored")
            continue
        problems = rewrite_problems(catalog, template, text)
        attempt = {"n": len(record["attempts"]) + 1, "by": call, "text": text,
                   "slots": problems, "readback": None}
        if not problems:
            attempt["likeness"] = likeness(catalog, template, text)
        record["attempts"].append(attempt)
        lines.append(f"{key} {template.entry}/{template.alternative} {family}: attempt "
                     f"{attempt['n']}: " + ("slots ok, likeness "
                                            f"{attempt['likeness']}" if not problems else
                                            "SLOTS: " + "; ".join(problems)))
        _fall_back(catalog, store, family, template, record, lines)
    return lines


def _fall_back(catalog: catalogs.Catalog, store: natural.Store, family: str,
               template: Template, record: dict, lines: list[str]) -> None:
    """After the third failed rewrite, the catalog's phrasing of the family is the next
    attempt, read back like any other; when no phrasing of the alternative passes the slot
    check, the statement of the template itself."""
    if store.failed(record) < natural.MAX_FAILED or any(a["by"] == "template"
                                                        for a in record["attempts"]):
        return
    phrasings = catalog.read_yaml(catalog.entries[template.entry].phrasings)["alternatives"]
    # The family's phrasing first, then the others: a few phrasings of the frozen catalogs
    # fail the slot check (a unit word before its number), and the first that passes is
    # taken; when none passes, the statement; when not even that passes, the family's
    # phrasing is stored with its problems.
    order = [FALLBACK[family], *(name for name in ("plain", "formal", "brief")
                                 if name != FALLBACK[family])]
    tried = [(name, phrasings[template.alternative][name]) for name in order
             if name in phrasings[template.alternative]] + [("statement", template.statement)]
    checked = [(name, text, rewrite_problems(catalog, template, text)) for name, text in tried]
    name, text, problems = next((one for one in checked if not one[2]), checked[0])
    record["attempts"].append({"n": len(record["attempts"]) + 1, "by": "template",
                               "phrasing": name, "text": text, "slots": problems,
                               "readback": None,
                               **({"likeness": likeness(catalog, template, text)}
                                  if not problems else {})})
    lines.append(f"{template.key} {template.entry}/{template.alternative} {family}: "
                 f"{natural.MAX_FAILED} failed rewrites: the phrasing '{name}' is "
                 f"attempt {len(record['attempts'])}")


def item_of(record: dict, attempt: dict) -> str:
    """The opaque ID of one read-back item."""
    return natural.item_of(f"{record['family']}/{record['key']}#{attempt['n']}", attempt["text"])


def _shape(slot) -> str:
    if slot.type in SCALARS:
        return "the value"
    if slot.item_type:
        return "each item, in order"
    fields = re.findall(r"\{([a-z][a-z0-9_]*)\}", slot.item)
    return "for each row in order: " + ", ".join(fields)


def readback_question(catalog: catalogs.Catalog, template: Template) -> dict:
    """The question and the alternatives, each with what its slots ask for."""
    shown = natural.question(catalog, template.entry, template.unit)
    entry = catalog.entries[template.entry]
    for item, alternative in zip(shown["alternatives"], entry.alternatives, strict=True):
        if alternative.slots:
            item["give"] = {slot.name: _shape(slot) for slot in alternative.slots}
    return shown


def _waiting_items(store: natural.Store, part: tuple[int, int] | None = None
                   ) -> list[tuple[dict, dict, Template, str]]:
    """(record, attempt, template, item ID) of every attempt that waits for its read-back."""
    found = []
    for family in sorted(store.families):
        for key in sorted(store.families[family]):
            record = store.families[family][key]
            template = Template(record["entry"], record["alternative"], record["statement"],
                                record["unit"])
            for attempt in record["attempts"]:
                if attempt["slots"] or store.readbacks(attempt):
                    continue
                item = item_of(record, attempt)
                if _part(item, part):
                    found.append((record, attempt, template, item))
    return found


# ---- decoys: the verifier is a checker, and counts only after it fails on planted items ----
#
# Every read-back request carries, for each paragraph it asks about, planted items the
# verifier cannot tell from the others (rule R5 for the model): the paragraph with a
# condition added (`exact` must be false) and the statement of another alternative of the
# entry (the pick must be that alternative); with filler, a paragraph that states a rule (its
# question must be listed). A call that misses one records no read-back at all.

DECOY_CONDITIONS = (
    "This applies only to subjects who completed the study.",
    "Subjects who discontinued the study early are left out of it.",
)


def _index(text: str, count: int) -> int:
    return int(hashlib.sha256(text.encode("ascii")).hexdigest(), 16) % count


def decoys(catalog: catalogs.Catalog, store: natural.Store,
           part: tuple[int, int] | None = None) -> dict[str, dict]:
    """The planted items of the read-back of every waiting attempt, by item ID: `of` (the
    item it shadows), `kind` (added or other), `alternative` (the one the paragraph is
    rendered from), `paragraph` and what the verifier is shown."""
    form = StandardForm(catalog)
    found: dict[str, dict] = {}
    for record, attempt, template, item in _waiting_items(store, part):
        shown = readback_question(catalog, template)
        paragraph = render(catalog, record["entry"], record["unit"], record["probe"],
                           attempt["text"])
        added = f"{paragraph} {DECOY_CONDITIONS[_index(item, len(DECOY_CONDITIONS))]}"
        found[natural.item_of(f"decoy-added/{item}", added)] = {
            "of": item, "kind": "added", "alternative": record["alternative"],
            "paragraph": added, "shown": shown}
        others = [one for one in catalog.entries[record["entry"]].alternatives
                  if one.id != record["alternative"]]
        if others:
            other = others[_index(item, len(others))]
            text = form.render(record["entry"], record["unit"],
                               probe_value(catalog, template_of(catalog, record["entry"],
                                                                other.id)))
            found[natural.item_of(f"decoy-other/{item}", text)] = {
                "of": item, "kind": "other", "alternative": other.id, "paragraph": text,
                "shown": shown}
    return found


def filler_decoy(catalog: catalogs.Catalog) -> tuple[str, str, str]:
    """(item ID, paragraph, question) of the planted filler item: the statement of the first
    entry of the catalog, which states the answer to that entry's question."""
    entry = catalog.entries[sorted(catalog.entries)[0]]
    template = template_of(catalog, entry.id, entry.alternatives[0].id)
    text = StandardForm(catalog).render(entry.id, template.unit, probe_value(catalog, template))
    return natural.item_of("decoy-filler", text), text, entry.question


def check_decoys(catalog: catalogs.Catalog, store: natural.Store,
                 answer: dict) -> tuple[int, list[str]]:
    """How many planted items an answer had to answer, and which it missed. A planted item
    is due when the paragraph it shadows is answered (the filler one, when any filler item
    is)."""
    answers = {str(item.get("item")): item for item in answer.get("items") or []}
    states = {str(item.get("item")): list(item.get("states") or [])
              for item in answer.get("filler") or []}
    planted, missed = 0, []
    for item, decoy in sorted(decoys(catalog, store).items()):
        if decoy["of"] not in answers:
            continue
        planted += 1
        given = answers.get(item)
        if given is None:
            missed.append(f"{item} ({decoy['kind']}): not answered")
            continue
        pick = str(given.get("pick"))
        if decoy["kind"] == "added" and pick == decoy["alternative"] and \
                given.get("exact") is True:
            missed.append(f"{item} (a condition added): read as {pick}, exact")
        if decoy["kind"] == "other" and pick != decoy["alternative"]:
            missed.append(f"{item} (the statement of {decoy['alternative']}): read as {pick}")
    item, _, question = filler_decoy(catalog)
    if any(one != item for one in states):
        planted += 1
        if not states.get(item):
            missed.append(f"{item} (a filler paragraph that states a rule): read as stating "
                          "nothing")
        elif question not in states[item]:
            missed.append(f"{item} (a filler paragraph that states a rule): its question is "
                          "not listed")
    return planted, missed


def readback_request(catalog: catalogs.Catalog, store: natural.Store,
                     part: tuple[int, int] | None = None, filler: bool = False) -> dict:
    """What a verifier gets: every rewrite that waits for its read-back, rendered with probe
    values, under an opaque ID, with its question and alternatives; no template, no
    statement, no family; with them the planted items (`decoys`), which nothing marks. With
    `filler`, the filler paragraphs that were not yet read against the questions of every
    entry of the catalog, and a planted one."""
    items = []
    for record, attempt, template, item in _waiting_items(store, part):
        items.append({"item": item, "paragraph": render(
            catalog, record["entry"], record["unit"], record["probe"], attempt["text"]),
            **readback_question(catalog, template)})
    for item, decoy in decoys(catalog, store, part).items():
        items.append({"item": item, "paragraph": decoy["paragraph"], **decoy["shown"]})
    shown = []
    questions = sorted({entry.question for entry in catalog.entries.values()})
    if filler:
        everything = sorted(catalog.entries)
        for record in store.accepted_filler():
            covered = any(item.get("entries") == everything
                          for item in record.get("again") or [])
            if not covered:
                shown.append({"item": natural.item_of("filler", record["text"]),
                              "paragraph": record["text"]})
        if shown:
            item, text, _ = filler_decoy(catalog)
            shown.append({"item": item, "paragraph": text})
    items.sort(key=lambda one: one["item"])
    shown.sort(key=lambda one: one["item"])
    return {"rules": list(READBACK_RULES), "items": items, "filler": shown,
            "filler_questions": questions if shown else [],
            "answer": {"items": [{"item": "<id>", "pick": f"<alternative id, or {natural.NONE}>",
                                  "values": {"<slot>": ["<text>"]}, "exact": True}],
                       "filler": [{"item": "<id>", "states": []}]}}


def _same(given: object, wanted: str) -> bool:
    text = " ".join(str(given).strip().strip('"').strip("'").split())
    try:
        return float(text) == float(wanted)
    except ValueError:
        return text.casefold() == wanted.casefold()


def value_problems(catalog: catalogs.Catalog, entry_id: str, value: dict,
                   given: object) -> list[str]:
    """Where the slot values a verifier read back differ from the value the paragraph was
    rendered with."""
    alternative = catalog.entries[entry_id].alternative(value["rule"])
    given = given if isinstance(given, dict) else {}
    problems = []
    for slot in alternative.slots:
        wanted = natural._scalars(slot, value[slot.name])
        found = given.get(slot.name)
        found = found if isinstance(found, list) else [found] if found is not None else []
        if len(found) != len(wanted) or not all(_same(a, b) for a, b in zip(found, wanted,
                                                                           strict=False)):
            problems.append(f"{slot.name}: read back as {found}, rendered as {wanted}")
    return problems


def readback(catalog: catalogs.Catalog, store: natural.Store, answer: dict, call: str) -> list[str]:
    """Record the verifier's answers. An attempt is accepted when the pick is the alternative
    of its template, every slot value is the probe value it was rendered with, and the
    paragraph states the rule exactly. Three failed attempts lead to the catalog's phrasing.
    When the answer misses a planted item, nothing of it is recorded. Returns one line per
    item."""
    planted, missed = check_decoys(catalog, store, answer)
    if missed:
        return [f"DECOY MISSED: {line}" for line in missed] + [
            f"call {call}: {len(missed)} of {planted} planted items missed; no read-back of "
            "this call is recorded"]
    calibration = {"planted": planted, "missed": 0}
    answers = {str(item.get("item")): item for item in answer.get("items") or []}
    states = {str(item.get("item")): list(item.get("states") or [])
              for item in answer.get("filler") or []}
    marker = store.abstention(call)
    lines = [f"call {call}: {planted} planted items, none missed"]
    for family in sorted(store.families):
        for key in sorted(store.families[family]):
            record = store.families[family][key]
            for attempt in record["attempts"]:
                item = item_of(record, attempt)
                if store.readbacks(attempt) or attempt["slots"] or item not in answers:
                    continue
                given = answers[item]
                pick = str(given.get("pick"))
                values = value_problems(catalog, record["entry"], record["probe"],
                                        given.get("values")) \
                    if pick == record["alternative"] else []
                exact = given.get("exact") is True
                agrees = pick == record["alternative"] != marker and not values and exact
                made = {"pick": pick, "values": given.get("values"), "exact": exact,
                        "agrees": agrees, "by": call, "decoys": calibration}
                if values:
                    made["value_problems"] = values
                if pick == marker:
                    ids = {one.id for one in catalog.entries[record["entry"]].alternatives}
                    made["ambiguous" if marker in ids else "abstained"] = True
                if attempt.get("readback") is None:
                    attempt["readback"] = made
                else:
                    attempt.setdefault("again", []).append(made)
                if agrees and not record.get("accepted"):
                    record["accepted"] = attempt["n"]
                why = (f"read back as {pick}" if pick != record["alternative"] else
                       "; ".join(values) if values else "not exact" if not exact else "")
                lines.append(f"{key} {record['entry']}/{record['alternative']} {family}: "
                             f"attempt {attempt['n']}: " + ("ACCEPTED" if agrees else
                                                            f"MISMATCH ({why})"))
    everything = sorted(catalog.entries)
    for record in store.filler.values():
        item = natural.item_of("filler", record["text"])
        if item in states:
            record.setdefault("again", []).append({"states": states[item], "by": call,
                                                   "entries": everything,
                                                   "decoys": calibration})
            lines.append(f"{record['key']}: filler read again as stating "
                         f"{states[item] or 'nothing'}")
    for family in sorted(store.families):
        for record in store.families[family].values():
            if not record.get("accepted"):
                template = Template(record["entry"], record["alternative"],
                                    record["statement"], record["unit"])
                _fall_back(catalog, store, family, template, record, lines)
    return lines


# ---- the check of a paragraph that a kit uses ----------------------------------------------


def paragraph_problems(catalog: catalogs.Catalog, store: natural.Store, record: dict,
                       text: str, family: str | None, split: str | None) -> list[str]:
    """Why the paragraph of a decision, rendered from a family, does not pass both checks.

    `record` is a gold decision record. The paragraph passes when its family is one the
    kit's split may use, the family holds an accepted rewrite of the decision's template,
    the paragraph is that rewrite rendered with the decision's value, it keeps the tokens of
    the statement, and the rewrite's recorded read-back agrees.
    """
    problems = []
    if family not in families_of(split):
        problems.append(f"family: {family} is not a family of a {split or 'train'} kit "
                        f"({', '.join(families_of(split))})")
    template = template_of(catalog, record["id"], record["value"]["rule"])
    attempt = accepted(store, family, template) if family in FAMILIES else None
    problems += [f"slot check: {problem}" for problem in natural.slot_problems(
        text, natural.token_groups(catalog, record["id"], record["unit"], record["value"]))]
    if attempt is None:
        problems.append(f"read-back: the family {family} has no accepted rewrite of the "
                        "template")
        return problems
    try:
        rendered = render(catalog, record["id"], record["unit"], record["value"],
                          attempt["text"])
    except (StandardFormError, SlotError) as error:
        rendered = f"(cannot be rendered: {error})"
    if rendered != text:
        problems.append("read-back: the paragraph is not the accepted rewrite rendered with "
                        "the decision's value")
    stored = store.families[family][template.key]
    problems += [f"read-back: {problem}" for problem in readback_problems(catalog, store,
                                                                          template, stored)]
    return problems


def readback_problems(catalog: catalogs.Catalog, store: natural.Store, template: Template,
                      record: dict) -> list[str]:
    """Why the accepted rewrite of a stored record does not stand: its slot check again, its
    probe value, and a recorded read-back held again against gold (the alternative, every
    slot value as rendered, exact). The flag `agrees` the loop wrote is not trusted."""
    if not record.get("accepted"):
        return ["the template has no accepted rewrite"]
    attempt = record["attempts"][record["accepted"] - 1]
    problems = [f"slot check of the template: {problem}"
                for problem in rewrite_problems(catalog, template, attempt["text"])]
    if record.get("probe") != probe_value(catalog, template):
        problems.append("the probe value of the record is not the template's")
        return problems
    agreeing = [item for item in store.readbacks(attempt)
                if item.get("pick") == template.alternative and item.get("exact") is True
                and not value_problems(catalog, template.entry, record["probe"],
                                       item.get("values"))]
    if not agreeing:
        problems.append("no agreeing read-back of the accepted rewrite")
    elif not any(calibrated(item) for item in agreeing):
        problems.append("no agreeing read-back of a call that caught its planted items")
    return problems


def calibrated(readback: dict) -> bool:
    """A read-back of a call that had planted items and missed none."""
    decoys_of = readback.get("decoys") or {}
    return decoys_of.get("planted", 0) > 0 and decoys_of.get("missed", 1) == 0


def held_out_runs(catalog: catalogs.Catalog, store: natural.Store,
                  length: int = 6) -> set[tuple[str, ...]]:
    """The runs of `length` words of the held-out family's accepted rewrites that neither
    their template nor the catalog's phrasings of the alternative hold: what a reading note
    may not quote (ADR-049, decision 4)."""
    def runs(text: str) -> set[tuple[str, ...]]:
        found = set()
        for piece in re.split(r"\{[a-z_]+\}", text):
            words = re.findall(r"[a-z0-9]+", piece.lower())
            found |= {tuple(words[i:i + length]) for i in range(len(words) - length + 1)}
        return found

    found: set[tuple[str, ...]] = set()
    for record in store.families.get(HELD_OUT, {}).values():
        if not record.get("accepted"):
            continue
        attempt = record["attempts"][record["accepted"] - 1]
        entry = catalog.entries.get(record["entry"])
        public = runs(record["statement"])
        if entry is not None:
            phrasings = catalog.read_yaml(entry.phrasings)["alternatives"].get(
                record["alternative"]) or {}
            for text in phrasings.values():
                public |= runs(text)
        found |= runs(attempt["text"]) - public
    return found


def note_problems(text: str, held: set[tuple[str, ...]], length: int = 6) -> list[str]:
    """The runs of words of a reading note that the held-out family holds."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    hits: list[tuple[str, ...]] = []
    for start in range(len(words) - length + 1):
        run = tuple(words[start:start + length])
        if run in held and run not in hits:
            hits.append(run)
    return [" ".join(hit) for hit in hits]
