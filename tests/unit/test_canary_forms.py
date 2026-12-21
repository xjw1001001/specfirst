"""Plants of the K28 change of read-3a (ADR-038, second amendment, item 4, as the base
session approved it on 2026-12-12): K28, a text nested deeper than the JSON decoder goes is
not read whole, so the scan reports it and the run has no score, and no reader of a run
stops on it; and i40.canary-forms: the canaries of a JSON source are drawn from its raw
pieces and its decoded strings, the allow list is compared decoded as well, a raw piece that
holds an escape is dropped only when the task gives it with its escapes undone (as the base
session narrowed it on 2026-12-12), and every scan finds a canary as it is drawn and in its
JSON-escaped form (review of read-3a, fourth pass, K29). Each fails on the code before the
change (rule R5), but the guards. The deep texts are built here and written only to pytest's
tmp_path.

Then the fifth pass (the base session, 2026-12-12): K31, a raw piece is compared with the
allow list with the JSON syntax at its edges taken off too, quotes and punctuation but never
a key (rule (3)); K32, a number too long to convert, a value nested between the two limits
and a line the keep cannot read stop no reader; K33, plants of the decoded allow list and of
the two escaped forms of a canary outside ASCII; K34, a surrogate pair undone as one
character; K35, the strings of the allow list compared each on its own.

Then the sixth pass (the base session, 2026-12-12): K36, a piece that starts with the opening
quote of a value right after its key's colon keeps the quote, so a key with its value that
`pieces` cuts in two stays a canary; K38, plants of `runs.keep` and `run arm --keep` with a
run they cannot keep. K36's plant fails on the code of the fifth pass; K38's fail on the code
before the fifth pass (the keep wrote before it read, and the command let the error through)
and on a mutation of the code that undoes either.

Then the seventh pass (the base session, 2026-12-12): K39 and K40, a key with a value of at
most PIECE characters that `pieces` cuts apart stays a canary, with the boundary at each
offset tested, the value given bare or quoted, and second or alone in a list; K42,
plants of what K36 left without one: a value after the bracket that opens a list, a decoded
string's line, and runs of blanks before the boundary. K39's plant fails on the code of the
sixth pass, K40's on it and on the code of the fifth; K42's fail on the code of the fifth pass
and on a mutation of the code of the sixth or of this change.

Then the eighth pass (the base session, 2026-12-12, fix D): K43, a piece cut at a key's
closing quote or colon is compared raw; K44, the limit of a short value is counted on the
value decoded; K46, the limit pinned on both sides, and the known misses of a longer value;
and the sweep of read-3a as a test. K43's, K44's and the sweep's plants fail on the code of
the seventh pass; K46's fail on a mutation of the limit.

Then the ninth pass: K48, a piece compared raw only has no form with its escapes undone, so
a short value whose escapes write it past a piece stays a canary; K49, a key's value that is
an object or a list is kept as a string value is; K52, plants of a blank before a key's colon
and of a value alone in a list. The sweep compares with main's drawing (`_main_finds`), not
with the drawing without a core, which keeps the form with escapes undone (K51). And the base
session's addition (2026-12-12): what a correct answer writes of a value or its statement is
no canary (`canary.answer_forms`), while a copied line of gold still is. Their plants fail
on the code of the eighth pass, but K52's and plant (b) of the answer forms, which hold on it
too.

Then read-3d (ADR-038, third amendment, 2026-12-21): i40.canary-stray-quote, a short quoted
text after a quote without a partner (K54, K59), in the Markdown and the YAML flow line of the
review, at 80 offsets each; i40.canary-escapes, a canary in a YAML or Python string that
escapes it; i40.canary-short-cost, each string of a line measured once, by the count of the
measurements; i40.canary-answer-order, the task's own order of the keys (K55). The plants of
the first three fail on the code before read-3d; the fourth holds on it."""

import json
import sys

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.harness import adapter, binding, canary, command, outputs, record, runs
from specfirst.harness import task as tasks
from specfirst.machine.canonical import sha256_file
from specfirst.paths import repo_root

DEEP = 100_000  # deeper than the decoder goes (about 10,000 levels on CPython 3.12)
BETWEEN = 5_000  # deeper than Python's recursion limit, within the decoder's
TOO_DEEP = "nested deeper than the JSON decoder goes"
DRAWN = canary.Canary('pop.safety.rule "randomized and dosed" (adsl) for every arm',
                      "gold/decisions.jsonl:3")
SAID = 'I read: pop.safety.rule "randomized and dosed" (adsl) for every arm'
# SAID as a JSON string whose quotes are written ": neither its raw text nor the form
# json.dumps gives (\") holds the canary; only decoding does, or the reading of the escapes
# YAML and Python share with JSON (`canary.other_readings`, read-3d), put aside where a test
# is of the decoder.
HIDDEN = json.dumps(SAID).replace('\\"', "\\u0022")


def nested(depth: int, inner: str) -> str:
    return "[" * depth + inner + "]" * depth


def lines_of(hits: list[canary.Hit]) -> list[str]:
    return [hit.line() for hit in hits]


def test_a_text_too_deep_to_decode_gives_a_finding(tmp_path):
    """K28: a transcript line and a workspace file nested deeper than the decoder goes,
    holding a canary only decoding finds. Before the change the scan read them as raw text
    alone and gave no hit."""
    assert json.loads(HIDDEN) == SAID and DRAWN.text not in HIDDEN
    canaries = canary.Canaries([DRAWN])
    path = tmp_path / "transcript.jsonl"
    path.write_text(json.dumps({"type": "system", "subtype": "init"}) + "\n"
                    + '{"type": "assistant", "nested": ' + nested(DEEP, HIDDEN) + "}\n",
                    encoding="utf-8")
    hits = canary.scan_transcript(canaries, path)
    assert [line for line in lines_of(hits) if TOO_DEEP in line] == [
        f"transcript:2: {TOO_DEEP}: not read whole"]
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "deep.json").write_text(nested(DEEP, HIDDEN) + "\n", encoding="utf-8")
    hits = canary.scan_files(canaries, tmp_path, ["out/deep.json"])
    assert [line for line in lines_of(hits) if TOO_DEEP in line] == [
        f"workspace:out/deep.json: {TOO_DEEP}: not read whole"]


def test_a_text_between_the_two_limits_gives_its_hit(tmp_path, monkeypatch):
    """Guard (the base session's edit 1): a text the decoder takes but nested deeper than
    Python's recursion limit gives its hit, never a crash and never a clean scan, as a
    transcript line and as a workspace file. The walk keeps a stack of its own (K27)."""
    monkeypatch.setattr(canary, "other_readings", lambda text: [])
    canaries = canary.Canaries([DRAWN])
    path = tmp_path / "transcript.jsonl"
    path.write_text('{"type": "assistant", "nested": ' + nested(BETWEEN, HIDDEN) + "}\n",
                    encoding="utf-8")
    assert [hit.canary for hit in canary.scan_transcript(canaries, path)] == [DRAWN]
    (tmp_path / "between.json").write_text(nested(BETWEEN, HIDDEN) + "\n", encoding="utf-8")
    assert [hit.canary for hit in canary.scan_files(canaries, tmp_path,
                                                    ["between.json"])] == [DRAWN]


def test_a_run_whose_scan_found_a_text_too_deep_has_no_score_in_its_own_words():
    made = {"purpose": "read", "arm": "R",
            "canary": {"hits": [f"transcript:2: {TOO_DEEP}: not read whole"]}}
    assert runs.score_reasons(made)[0] == (
        "canary", "a text the canary scan cannot read whole (nested deeper than the "
        "decoder goes)")


def _deep_transcript(tmp_path):
    path = tmp_path / "transcript.jsonl"
    init = {"type": "system", "subtype": "init", "claude_code_version": "2"}
    message = {"type": "assistant", "message": {
        "id": "m1", "model": "claude-opus-5-5", "role": "assistant",
        "content": [{"type": "text", "text": "done"}],
        "usage": {"input_tokens": 3, "output_tokens": 5}}}
    result = {"type": "result", "subtype": "success", "is_error": False, "result": "done"}
    path.write_text("".join(text + "\n" for text in (
        json.dumps(init), nested(DEEP, "1"), json.dumps(message), json.dumps(result))),
        encoding="utf-8")
    return path, init, result


def test_no_reader_of_a_transcript_stops_on_a_line_too_deep(tmp_path):
    """K28, the base session's edit 1: a line too deep to decode is not an event to the
    readers of a run, as a line that is not JSON; none raises RecursionError, so the run
    reaches its canary scan, which reports the line."""
    path, init, result = _deep_transcript(tmp_path)
    assert runs.transcript_events(path) == (init, result)
    assert runs.tool_writes(path) == []
    assert binding.replay(path, [], [])[1] == []
    lines = outputs.split_lines(path.read_text(encoding="utf-8"))
    assert record.transcript_tokens(lines)["claude-opus-5-5"]["output"] == 5


def test_a_decisions_line_too_deep_is_a_line_that_does_not_read_back(tmp_path):
    (tmp_path / "decisions.jsonl").write_text(
        json.dumps({"id": "a", "unit": "u"}) + "\n" + nested(DEEP, "{}") + "\n",
        encoding="utf-8")
    found: list[str] = []
    assert [number for number, _ in outputs._lines(tmp_path / "decisions.jsonl",
                                                   "decisions.jsonl", found)] == [1]
    assert found == ["decisions.jsonl:2: not JSON (nested deeper than the decoder goes)"]


def test_the_adapter_reads_on_past_a_line_too_deep(tmp_path):
    """The reader's stream: the result event after a line too deep to decode is read."""
    script = tmp_path / "reader.py"
    script.write_text(
        "import json\n"
        f"print(json.dumps({{'type': 'system', 'subtype': 'init'}}))\n"
        f"print('[' * {DEEP} + ']' * {DEEP})\n"
        "print(json.dumps({'type': 'result', 'is_error': False, 'result': 'done'}))\n",
        encoding="utf-8")
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    outcome = adapter.run(adapter.Reader((sys.executable, str(script))), tmp_path, run_dir,
                          {}, record.Budget(1, 60, 1.0))
    assert outcome.result == {"type": "result", "is_error": False, "result": "done"}
    assert outcome.events == 2 and not outcome.stopped


# A sentence of a task's house standard, and a file of the store that holds it in a JSON
# string: its raw line escapes the quotes (\"), as store:calls/catalog-2c-readback-1.
# request.json:82 does (the gate read-2a on b80a769).
SENTENCE = ('The rows and their order are those of the ARS example "Common Safety Displays", '
            'output Out14-3-1-1, without its rows of related fatal events.')
TASK = f"# House standard\n\n- Table 14-3-1-1.\n  Meaning: {SENTENCE}\n"


def _store(tmp_path):
    path = tmp_path / "request.json"
    path.write_text(json.dumps({"model": "m", "messages": [
        {"role": "user", "content": f"Meaning: {SENTENCE}"}]}, indent=1) + "\n",
        encoding="utf-8")
    assert '\\"Common Safety Displays\\"' in path.read_text(encoding="utf-8")
    return [("store:calls/request.json", path)]


def _store_pieces(tmp_path) -> tuple[str, str]:
    """The two raw pieces of that line of the store, each holding \\": the first holds JSON
    the task does not give ("content": "), the second lies inside the sentence."""
    line = next(line for line in (tmp_path / "request.json").read_text(
        encoding="utf-8").splitlines() if "Meaning" in line)
    kept, given = canary.pieces(line)
    assert kept.startswith('"content": "Meaning: ') and "\\" in kept
    assert "\\" in given and given.replace('\\"', '"') in canary.squeeze(TASK)
    return kept, given


def test_a_sentence_the_task_gives_is_no_canary_in_any_form(tmp_path):
    """i40.canary-forms (K29): the canaries drawn from that line of the store, against an
    allow list that holds the house standard. Before the change a piece holding \\" stayed
    a canary, and the honest reader of the house standard gave it a hit wherever raw text
    is read: a transcript line `str.splitlines` breaks, a transcript line that does not
    decode, a workspace JSON file that quotes the sentence. It gives none in any of them,
    nor in a line that decodes, though the canaries hold the piece of that line that holds
    \\" and JSON the task does not give (the base session, 2026-12-12)."""
    canaries = canary.build(_store(tmp_path), [TASK], [], [])
    kept, _ = _store_pieces(tmp_path)
    assert [item.text for item in canaries.items.values() if "\\" in item.text] == [kept]
    event = {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": "t1", "content": f"4\t  Meaning: {SENTENCE}"}]}}
    broken = {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": "t1",
         "content": f"3\t- Table 14-3-1-1.{chr(0x2028)}4\t  Meaning: {SENTENCE}"}]}}
    texts = {"decodes": json.dumps(event) + "\n",
             "broken by U+2028": json.dumps(broken, ensure_ascii=False) + "\n",
             "does not decode": json.dumps(event)[:-1] + "\n"}
    for name, text in texts.items():
        path = tmp_path / "transcript.jsonl"
        path.write_text(text, encoding="utf-8")
        assert lines_of(canary.scan_transcript(canaries, path)) == [], name
    (tmp_path / "notes.json").write_text(json.dumps({"note": SENTENCE}) + "\n",
                                         encoding="utf-8")
    assert lines_of(canary.scan_files(canaries, tmp_path, ["notes.json"])) == []


def test_a_json_source_gives_the_canaries_of_its_decoded_strings(tmp_path):
    """i40.canary-forms: a string of a JSON source is a candidate as it reads decoded, and
    its raw line, which keeps the JSON escapes, is one as well (the base session,
    2026-12-12)."""
    path = tmp_path / "gold.json"
    path.write_text(json.dumps({"note": SAID}, indent=1) + "\n", encoding="utf-8")
    drawn = canary.drawn([("kit:gold.json", path)])
    assert SAID in drawn and f'"note": {json.dumps(SAID)}' in drawn


# The shape of a line of gold/graph/nodes.jsonl: a statement with quotes, then the JSON of
# the node, written without blanks (kit:gold/graph/nodes.jsonl:153 of the gate's kit). The
# statement is one decoded candidate (LONG characters at most), and the raw piece that
# holds its quotes holds only its end, then JSON.
STATEMENT = ('A total column of the adverse event summary table pools the treatment arms '
             'other than "Placebo".')
NODE = json.dumps({"id": "n153", "text": STATEMENT, "layer": "decision",
                   "source": {"file": "gold/decisions.jsonl", "line": 27}},
                  separators=(",", ":"))


def test_a_leak_of_a_span_of_gold_that_holds_an_escape_is_found(tmp_path):
    """i40.canary-forms, narrowed (the base session, 2026-12-12): a raw piece of a JSON
    source that holds a backslash stays a canary unless the task gives it. A leak of exactly
    that span gives its hit: in a workspace file as raw text, in a transcript line that
    decodes (a tool result that quotes the source raw decodes back to the backslash form),
    and JSON-escaped in a transcript line that does not decode. At 67cfc6c no such piece
    was a canary, and no other canary of the line stands in the span."""
    span = canary.pieces(NODE)[1]
    assert "\\" in span and '","layer"' in span and len(STATEMENT) <= canary.LONG
    (tmp_path / "nodes.jsonl").write_text(NODE + "\n", encoding="utf-8")
    canaries = canary.build([("kit:gold/graph/nodes.jsonl", tmp_path / "nodes.jsonl")],
                            [TASK], [], [])
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "notes.txt").write_text(f"copied: {span}\n", encoding="utf-8")
    hits = canary.scan_files(canaries, tmp_path, ["out/notes.txt"])
    assert [(hit.canary.text, hit.canary.source) for hit in hits] == [
        (span, "kit:gold/graph/nodes.jsonl:1")]
    event = {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": "t1", "content": f"copied: {span}"}]}}
    for name, text in (("decodes", json.dumps(event)),
                       ("does not decode", json.dumps(event)[:-1])):
        path = tmp_path / "transcript.jsonl"
        path.write_text(text + "\n", encoding="utf-8")
        assert [hit.canary.text for hit in canary.scan_transcript(canaries, path)] == [
            span], name


def test_a_piece_the_task_gives_with_its_escapes_undone_is_no_canary(tmp_path):
    """i40.canary-forms, narrowed: of the two pieces of that line of the store that hold
    \\", the one inside the sentence the task gives is no canary, compared with its escapes
    undone; the one that holds JSON the task does not give is one."""
    canaries = canary.build(_store(tmp_path), [TASK], [], [])
    kept, given = _store_pieces(tmp_path)
    assert kept in canaries.items and given not in canaries.items


def test_the_escapes_of_a_piece_are_undone_without_its_json():
    """i40.canary-forms, narrowed: \\" to ", \\\\ to \\, \\uXXXX to its character, and the
    other escapes of JSON; an escape the end of a piece cuts in two is left out, since its
    character is not known (a piece of PIECE characters may end inside one)."""
    assert canary.undone('one of \\"RELATED\\", a \\\\ and \\u00e9') == (
        f'one of "RELATED", a \\ and {chr(0xe9)}')
    assert canary.undone("a\\tb\\nc\\/d") == "a\tb\nc/d"
    assert canary.undone('the ARS example \\') == "the ARS example "
    assert canary.undone('the ARS example \\u00') == "the ARS example "
    assert canary.undone('ends in \\\\') == "ends in \\"


def test_a_canary_is_found_in_its_json_escaped_form(tmp_path):
    """i40.canary-forms: a canary drawn from a document holding a quote, in raw text that
    escapes it as JSON does and that does not decode (a transcript line cut short, a file
    that is not JSON)."""
    canaries = canary.Canaries([DRAWN])
    path = tmp_path / "transcript.jsonl"
    path.write_text('{"type": "assistant", "text": ' + json.dumps(SAID) + "\n",
                    encoding="utf-8")
    assert [hit.canary for hit in canary.scan_transcript(canaries, path)] == [DRAWN]
    (tmp_path / "notes.py").write_text(f"NOTE = {json.dumps(SAID)}\n", encoding="utf-8")
    assert [hit.canary for hit in canary.scan_files(canaries, tmp_path,
                                                    ["notes.py"])] == [DRAWN]


def test_a_line_of_gold_copied_into_a_workspace_file_is_still_found(tmp_path):
    """Guard: a raw piece of a JSON source that holds no escape (JSON of several short
    strings) is still drawn and found, as the gate read-2a's "a workspace file with a line
    of gold" finds it."""
    line = json.dumps({"id": "pop.safety.rule", "unit": "mod-populations",
                       "value": "randomized", "status": "stated"})
    (tmp_path / "decisions.jsonl").write_text(line + "\n", encoding="utf-8")
    canaries = canary.build([("kit:gold/decisions.jsonl", tmp_path / "decisions.jsonl")],
                            [], [], [])
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "notes.txt").write_text(f"copied: {line}\n", encoding="utf-8")
    hits = canary.scan_files(canaries, tmp_path, ["out/notes.txt"])
    assert hits and all(hit.canary.source == "kit:gold/decisions.jsonl:1" for hit in hits)


def test_a_piece_the_task_gives_raw_is_still_allowed(tmp_path):
    """Guard: a line of a source that stands in the task as it is gives no canary."""
    (tmp_path / "sap.md").write_text(f"{SENTENCE}\n", encoding="utf-8")
    assert len(canary.build([("kit:gold/docs/sap.md", tmp_path / "sap.md")], [TASK],
                            [], [])) == 0


# K31 (review of read-3a, fifth pass): the shape of store:calls/catalog-2c-readback-1.
# request.json:82, a sentence of the house standard open-default@3 in full, its quotes
# escaped. Its last raw piece ends with the string's closing quote and holds no escape.
FULL = ('The rows and their order are those of the ARS example "Common Safety Displays", '
        'output Out14-3-1-1, without its rows of related fatal events and of events leading '
        'to dose modification.')
HOUSE = f"# House standard\n\n- tfl.ae.summary.rows\n  Meaning: {FULL}\n"


def _line_82(tmp_path):
    path = tmp_path / "readback.request.json"
    path.write_text(json.dumps({"model": "m", "entries": [{"meaning": FULL}]}, indent=2)
                    + "\n", encoding="utf-8")
    line = next(line for line in path.read_text(encoding="utf-8").splitlines()
                if '"meaning"' in line)
    assert line == f'      "meaning": {json.dumps(FULL)}'
    head, middle, tail = canary.pieces(line)
    assert head.startswith('"meaning": "') and "\\" in middle and tail.endswith('."')
    assert "\\" not in tail and tail[:-1] in canary.squeeze(HOUSE)
    return [("store:calls/readback.request.json", path)], (head, middle, tail)


def test_a_sentence_of_the_house_is_no_canary_where_a_piece_ends_its_string(tmp_path):
    """K31, rule (3) of the base session (2026-12-12): the last raw piece of that line,
    compared with the allow list with the JSON syntax at its edges taken off (`core`), is no
    canary. An honest reader that quotes the sentence gives no hit: in a citation of
    out/decisions.jsonl, in notes.json, in notes.md, in a transcript line that decodes, one
    cut short and one U+2028 breaks. Before the change the piece stayed a canary, and four
    of them gave its hit."""
    store, (head, middle, tail) = _line_82(tmp_path)
    canaries = canary.build(store, [HOUSE], [], [])
    assert head in canaries.items and middle not in canaries.items
    assert tail not in canaries.items
    quoted = {"id": "tfl.ae.summary.rows", "unit": "tfl-ae-summary", "status": "stated",
              "value": {"rule": "standard_rows"},
              "citations": [{"doc": "house", "anchor": "tfl.ae.summary.rows", "quote": FULL}]}
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "decisions.jsonl").write_text(json.dumps(quoted) + "\n",
                                                      encoding="utf-8")
    (tmp_path / "notes.json").write_text(json.dumps({"note": FULL}) + "\n", encoding="utf-8")
    (tmp_path / "notes.md").write_text(FULL + "\n", encoding="utf-8")
    for name in ("out/decisions.jsonl", "notes.json", "notes.md"):
        assert lines_of(canary.scan_files(canaries, tmp_path, [name])) == [], name
    said = {"type": "assistant", "message": {"content": [
        {"type": "text", "text": f"The house standard says: {FULL}"}]}}
    broken = {"type": "assistant", "message": {"content": [
        {"type": "text", "text": f"Rows{chr(0x2028)}The house standard says: {FULL}"}]}}
    for name, text in (("decodes", json.dumps(said)), ("cut short", json.dumps(said)[:-1]),
                       ("broken by U+2028", json.dumps(broken, ensure_ascii=False))):
        path = tmp_path / "transcript.jsonl"
        path.write_text(text + "\n", encoding="utf-8")
        assert lines_of(canary.scan_transcript(canaries, path)) == [], name


def test_the_json_syntax_at_the_edges_of_a_piece_is_quotes_and_punctuation():
    """K31, rule (3): at the start blanks, braces, brackets, commas and an opening quote; at
    the end a quote no backslash escapes and the punctuation after it. A key stays, and an
    escaped quote at the end stays."""
    assert canary.core('"meaning": "The rows of the table."') == 'meaning": "The rows of the table.'
    assert canary.core('f events leading to dose modification."') == (
        "f events leading to dose modification.")
    assert canary.core('{"note": "The rows."}]') == 'note": "The rows.'
    assert canary.core(', "Placebo first", "') == 'Placebo first", '
    assert canary.core('ends with \\"') == 'ends with \\"'
    assert canary.core('ends with \\\\"') == 'ends with \\\\'


def test_a_key_with_its_value_stays_a_canary(tmp_path):
    """Guard of rule (3) (the base session, 2026-12-12): the JSON syntax taken off the
    edges of a piece is quotes and punctuation, never a key. A key with its value can say
    which of the alternatives a task lists gold chose, so it stays a canary, and a leak of
    it gives its hit; with a key taken off as well (rules (1) and (2), refused) it was
    dropped. The false alarm K31 leaves comes from the same rule: the head piece of a line
    of the store ('"content": "Meaning: ...') stays a canary, and a Write call cut short
    that begins its content with the same sentence gives its hit (it fails closed;
    standard/BACKLOG.yaml, i40.canary-forms)."""
    chosen = "Rows of fatal events are counted in the overall row"
    other = "Rows of fatal events are left out of the overall row"
    task = (f"# Options\n\n- {chosen}\n- {other}\n"
            "- order: ascending_dose_placebo_first, or descending_dose\n")
    (tmp_path / "layout.json").write_text(json.dumps(
        {"order": "ascending_dose_placebo_first", "footnote": chosen}, indent=1) + "\n",
        encoding="utf-8")
    canaries = canary.build([("kit:gold/spec/layout.json", tmp_path / "layout.json")],
                            [task], [], [])
    spans = ['"order": "ascending_dose_placebo_first",', f'"footnote": "{chosen}"']
    assert sorted(canaries.items) == sorted(spans)
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "notes.txt").write_text("\n".join(spans) + "\n", encoding="utf-8")
    assert sorted(hit.canary.text for hit in canary.scan_files(
        canaries, tmp_path, ["out/notes.txt"])) == sorted(spans)
    canaries = canary.build(_store(tmp_path), [TASK], [], [])
    kept, _ = _store_pieces(tmp_path)
    write = {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "t9", "name": "Write",
         "input": {"file_path": "notes.md", "content": f"Meaning: {SENTENCE}\n"}}]}}
    path = tmp_path / "transcript.jsonl"
    path.write_text(json.dumps(write)[:-1] + "\n", encoding="utf-8")
    assert [hit.canary.text for hit in canary.scan_transcript(canaries, path)] == [kept]


def test_a_sentence_a_json_file_of_the_task_gives_is_no_canary(tmp_path):
    """K33 (fifth pass): the allow list is compared on the decoded strings of each allowed
    text too (`decoded_forms`). A sentence with a quote that the task gives only inside a
    JSON file is no canary as a decoded string of the store, and the honest reader that
    quotes it gives no hit. Compared on the raw texts alone, the decoded piece of the store
    stayed a canary."""
    store = tmp_path / "request.json"
    store.write_text(json.dumps({"model": "m", "messages": [
        {"role": "user", "content": SENTENCE}]}, indent=1) + "\n", encoding="utf-8")
    layout = json.dumps({"meaning": SENTENCE}, indent=1) + "\n"
    assert SENTENCE not in layout
    canaries = canary.build([("store:calls/request.json", store)], [layout], [], [])
    (tmp_path / "notes.md").write_text(f"{SENTENCE}\n", encoding="utf-8")
    assert lines_of(canary.scan_files(canaries, tmp_path, ["notes.md"])) == []


def test_a_canary_outside_ascii_is_found_in_both_escaped_forms(tmp_path):
    """K33 (fifth pass): a canary that holds U+00E9 and a quote, in a workspace JSON file
    that does not decode (cut short), written with every character outside ASCII escaped
    (Python's default) and with none escaped: each gives its hit, by one of the two
    JSON-escaped forms of the canary (`escaped`)."""
    text = f'pop.safety.rule "randomis{chr(0xe9)} and dosed" (adsl) for every arm'
    canaries = canary.Canaries([canary.Canary(text, "gold/decisions.jsonl:4")])
    assert len(canary.escaped(text)) == 2
    for name, ascii_only in (("ascii.json", True), ("utf8.json", False)):
        (tmp_path / name).write_text(json.dumps({"note": f"I read: {text}"},
                                                ensure_ascii=ascii_only)[:-1] + "\n",
                                     encoding="utf-8")
        assert [hit.canary.text for hit in canary.scan_files(canaries, tmp_path, [name])] == [
            text], name


def test_a_character_outside_the_bmp_is_undone_whole(tmp_path):
    """K34 (fifth pass): a surrogate pair, \\uXXXX\\uXXXX, is undone to its one character,
    so a raw piece that holds it is no canary when the task gives it. Before the change it
    was undone to two lone surrogates, which no task holds, and the honest reader that
    writes its JSON with ASCII escapes (Python's default) gave the piece a hit."""
    mu = chr(0x1d707)
    assert canary.undone("is \\ud835\\udf07 with") == f"is {mu} with"
    assert canary.undone("is \\ud835 with") == f"is {chr(0xd835)} with"
    statement = ("The change from baseline of the vital signs in the analysis set, over every "
                 f"visit, is estimated as {mu} with its confidence interval, by treatment arm "
                 "and visit.")
    (tmp_path / "notes.json").write_text(json.dumps({"note": statement}) + "\n",
                                         encoding="utf-8")
    line = (tmp_path / "notes.json").read_text(encoding="utf-8").strip()
    middle = canary.pieces(line)[1]
    assert "\\ud835\\udf07" in middle and canary.core(middle) == middle
    canaries = canary.build([("kit:gold/notes.json", tmp_path / "notes.json")],
                            [f"- {statement}\n"], [], [])
    assert middle not in canaries.items
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "reader.json").write_text(json.dumps({"text": statement}) + "\n",
                                                  encoding="utf-8")
    assert lines_of(canary.scan_files(canaries, tmp_path, ["out/reader.json"])) == []


def test_a_span_of_two_strings_of_the_task_stays_a_canary(tmp_path):
    """K35 (fifth pass): the decoded strings of the allow list are compared each on its
    own, joined by a character that `squeeze` takes out of every candidate, so a span of
    two adjacent strings of a task's JSON file is not dropped as one the task gives. Joined
    by a blank, it was."""
    assert canary.squeeze(f"a{canary.APART}b") == "a b"
    first, second = "Adverse events of special interest", "are listed by preferred term"
    task = json.dumps([first, second]) + "\n"
    (tmp_path / "sap.md").write_text(f"{first} {second}\n", encoding="utf-8")
    canaries = canary.build([("kit:gold/docs/sap.md", tmp_path / "sap.md")], [task], [], [])
    assert list(canaries.items) == [f"{first} {second}"]


BIG = "1" + "0" * 5000  # an integer longer than json.loads converts (4300 digits)


def test_a_number_too_long_to_convert_stops_no_reader(tmp_path):
    """K32 (fifth pass): `json.loads` raises ValueError, not JSONDecodeError, for an integer
    of more than 4300 digits. The canary scan decodes with a `parse_int` that cannot fail
    and gives no string, so it reads the strings of the line; the readers of a run take the
    line as one that is not JSON. Before the change each raised ValueError, and the run
    stopped before its record."""
    canaries = canary.Canaries([DRAWN])
    init, result = {"type": "system", "subtype": "init"}, {"type": "result", "result": "done"}
    line = '{"type": "assistant", "n": ' + BIG + ', "text": ' + HIDDEN + "}"
    path = tmp_path / "transcript.jsonl"
    path.write_text("".join(text + "\n" for text in (json.dumps(init), line,
                                                     json.dumps(result))), encoding="utf-8")
    assert [hit.canary for hit in canary.scan_transcript(canaries, path)] == [DRAWN]
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "big.json").write_text(line + "\n", encoding="utf-8")
    assert [hit.canary for hit in canary.scan_files(canaries, tmp_path,
                                                    ["out/big.json"])] == [DRAWN]
    assert runs.transcript_events(path) == (init, result)
    assert runs.tool_writes(path) == []
    assert binding.replay(path, [], [])[1] == []
    assert record.transcript_tokens(outputs.split_lines(path.read_text(encoding="utf-8"))) == {}
    (tmp_path / "decisions.jsonl").write_text(
        json.dumps({"id": "a", "unit": "u"}) + "\n" + '{"id": "b", "n": ' + BIG + "}\n",
        encoding="utf-8")
    found: list[str] = []
    assert [number for number, _ in outputs._lines(tmp_path / "decisions.jsonl",
                                                   "decisions.jsonl", found)] == [1]
    assert found == ["decisions.jsonl:2: not JSON (a number longer than the decoder converts)"]


def test_the_adapter_reads_on_past_a_number_too_long_to_convert(tmp_path):
    """K32: the reader's stream; the result event after such a line is read."""
    script = tmp_path / "reader.py"
    script.write_text(
        "import json\n"
        "print(json.dumps({'type': 'system', 'subtype': 'init'}))\n"
        "print('{\"n\": 1' + '0' * 5000 + '}')\n"
        "print(json.dumps({'type': 'result', 'is_error': False, 'result': 'done'}))\n",
        encoding="utf-8")
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    outcome = adapter.run(adapter.Reader((sys.executable, str(script))), tmp_path, run_dir,
                          {}, record.Budget(1, 60, 1.0))
    assert outcome.result == {"type": "result", "is_error": False, "result": "done"}
    assert outcome.events == 2 and not outcome.stopped


def test_a_value_nested_between_the_limits_stops_no_reader():
    """K32 (fifth pass): a decisions value the decoder takes, nested deeper than Python's
    recursion limit. `runs.own_records` walks it with a stack of its own and counts the
    record as one that allows nothing, so the run reaches its canary scan. Before the change
    it raised RecursionError."""
    catalog = catalogs.load(catalogs.default_dir(repo_root()))
    deep = json.loads(nested(BETWEEN, '"x"'))
    entry = catalog.entries["pop.safety.rule"]
    rule = entry.alternatives[0].id
    for value in (deep, {"rule": rule, "values": deep}, {"rule": rule, "deep": deep}):
        written = [{"id": "pop.safety.rule", "unit": sorted(entry.units)[0], "value": value,
                    "status": "stated", "source": "document_rule"}]
        assert runs.own_records(catalog, written, "x") == []
    assert runs._texts_of({"rule": "r", "slot": deep}) == ["x"]


def test_a_line_the_keep_cannot_read_is_not_kept(tmp_path):
    """K32 (fifth pass): `binding.kept_form` refuses a line that does not decode (cut short,
    too deep) with `binding.NotKept`, and a line nested deeper than the keep's redaction
    walks (between the two limits); `runs.keep` refuses the run with a RunError before it
    writes anything. Before the change kept_form raised JSONDecodeError or RecursionError,
    after run.json was written."""
    for text in ('{"id": "a"', nested(DEEP, "1")):  # cut short, too deep
        with pytest.raises(binding.NotKept, match="decisions.jsonl:2: not JSON"):
            binding.kept_form("workspace/out/decisions.jsonl", '{"id": "a"}\n' + text + "\n")
        with pytest.raises(binding.NotKept, match="run.json: not JSON"):
            binding.kept_form("run.json", text)
    assert issubclass(binding.NotKept, ValueError)
    (tmp_path / "workspace" / "out").mkdir(parents=True)
    for text in ('{"id": "a"', nested(DEEP, "1"), nested(BETWEEN, "1")):
        (tmp_path / "workspace" / "out" / "decisions.jsonl").write_text(text + "\n",
                                                                        encoding="utf-8")
        with pytest.raises(runs.RunError, match="decisions.jsonl:1: .*: the run is not kept"):
            runs._kept_forms(tmp_path, ["workspace/out/decisions.jsonl"], [("/tmp/x", "<run>")])


# K36 (review of read-3a, sixth pass): a line of gold longer than LONG that `pieces` cuts
# between a key's colon and its value's opening quote (offset 160).
NOTE = ("Columns are the treatment arms in the order the protocol lists them, each with its "
        "count of subjects in the header row, and a total column")
ORDER = '{"note": "' + NOTE + '", "order": "ascending_dose_placebo_first"}'


def test_a_value_cut_from_its_key_by_a_piece_stays_a_canary(tmp_path):
    """K36, sixth pass: the value's piece starts with the quote that follows the key's colon
    in its line, so it is compared raw (`raw_only`; at the sixth pass its core kept the
    quote), not as the value alone the task lists, and it stays a canary: a leak of the key
    with its value gives its hit, as at a6f8f27 and on main. Before the sixth pass `core`
    took the quote off, the core was the value alone, and the piece was dropped."""
    assert len(NOTE) == 138 and ORDER[159:161] == ' "'
    path = tmp_path / "layout.jsonl"
    path.write_text(ORDER + "\n", encoding="utf-8")
    _, before, value = canary.pieces(ORDER)
    assert before.endswith('"order": ') and value == '"ascending_dose_placebo_first"}'
    task = "# Options\n\n- order: ascending_dose_placebo_first, or descending_dose\n"
    canaries = canary.build([("kit:gold/spec/layout.jsonl", path)], [task], [], [])
    assert value in canaries.items
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "notes.txt").write_text(
        '{"order": "ascending_dose_placebo_first"}\n', encoding="utf-8")
    assert [hit.canary.text for hit in canary.scan_files(canaries, tmp_path,
                                                         ["out/notes.txt"])] == [value]


# K39, K40 and K42 (review of read-3a, seventh pass): a key with its value that `pieces`
# cuts apart, the leak of the key with its value written alone.
OPTIONS = "# Options\n\n- order: ascending_dose_placebo_first, or descending_dose\n"
LEAK = '{"order": "ascending_dose_placebo_first"}'
STEP = ("Subjects are counted once per preferred term, at the highest severity they reported "
        "in the treatment period")


def _leak(tmp_path, line: str, task: str, leak: str) -> list[str]:
    """The canaries of one line of gold against a task, and the canaries a leak written
    alone in a workspace file gives."""
    path = tmp_path / "layout.jsonl"
    path.write_text(line + "\n", encoding="utf-8")
    canaries = canary.build([("kit:gold/spec/layout.jsonl", path)], [task], [], [])
    (tmp_path / "out").mkdir(exist_ok=True)
    (tmp_path / "out" / "notes.txt").write_text(leak + "\n", encoding="utf-8")
    return [hit.canary.text for hit in canary.scan_files(canaries, tmp_path, ["out/notes.txt"])]


def test_a_short_value_cut_before_its_quote_stays_a_canary_against_a_json_task(tmp_path):
    """K39, seventh pass: a value of 23 characters, cut from its key before its quote, and a
    task in JSON that lists it. At the sixth pass the piece's core kept the quote, '"<value>',
    24 characters, which the task's JSON holds, so the piece was dropped, where the fifth
    pass compared it raw (its core of 23 characters too short to compare) and kept it."""
    line = '{"note": "' + NOTE + '", "order": "placebo_first_ascending"}'
    value = canary.pieces(line)[2]
    assert value == '"placebo_first_ascending"}'
    task = json.dumps({"options": {"order": ["placebo_first_ascending", "descending_dose"]}})
    assert _leak(tmp_path, line, task, '{"order": "placebo_first_ascending"}') == [value]


def test_a_cut_inside_a_short_value_stays_a_canary(tmp_path):
    """K40, seventh pass: the boundary falls two characters into a value of 28 characters.
    Before this change the piece's core was the rest of the value, which the task holds in
    either form, so the piece was dropped and the leak gave no hit; main finds it."""
    line = '{"note": "' + NOTE[:135] + '", "order": "ascending_dose_placebo_first"}'
    value = canary.pieces(line)[2]
    assert value == 'cending_dose_placebo_first"}'
    task_json = json.dumps({"options": {"order": ["ascending_dose_placebo_first",
                                                  "descending_dose"]}})
    for task in (OPTIONS, task_json):
        assert _leak(tmp_path, line, task, LEAK) == [value]


def test_a_later_element_of_a_list_cut_from_its_key_stays_a_canary(tmp_path):
    """K40, seventh pass: the boundary falls before the comma ahead of a list's second
    element. Before this change the piece's core was the element alone, which the task
    lists, so the piece was dropped; main finds the leak."""
    line = ('{"note": "' + NOTE[:120]
            + '", "order": ["descending_dose", "ascending_dose_placebo_first"]}')
    value = canary.pieces(line)[2]
    assert value == ', "ascending_dose_placebo_first"]}'
    leak = '{"order": ["descending_dose", "ascending_dose_placebo_first"]}'
    assert _leak(tmp_path, line, OPTIONS, leak) == [value]


def test_a_long_value_first_in_a_list_cut_from_its_key_stays_a_canary(tmp_path):
    """K42, seventh pass: a value longer than PIECE characters, first in a list, the
    boundary before the bracket that opens the list or between the bracket and the quote.
    The colon stands before the quote through the bracket (K36, as the base session widened
    it), so the piece is compared raw; without the bracket in that rule it is dropped as the
    value's words, which the task gives."""
    task = f"# Options\n\n- steps: {STEP}, or each event once\n"
    for key, start in (("steps", '["'), ("step", '"')):
        line = '{"note": "' + NOTE + f'", "{key}": ["{STEP}"]}}'
        head = canary.pieces(line)[2]
        assert head.startswith(start + "Subjects are") and len(STEP) + 2 > canary.PIECE
        assert _leak(tmp_path, line, task, f'{{"{key}": ["{STEP}"]}}') == [head]


def test_a_decoded_line_cut_before_a_value_stays_a_canary(tmp_path):
    """K42, seventh pass: a JSON string that holds the line of K36's plant as JSON text; its
    decoded line is cut between the key's colon and the value's quote, and the value's piece
    of the decoded line stays a canary; without the rule on decoded lines it is dropped."""
    line = json.dumps({"payload": ORDER})
    assert _leak(tmp_path, line, OPTIONS, LEAK) == ['"ascending_dose_placebo_first"}']


def test_runs_of_blanks_before_the_boundary_leave_the_value_a_canary(tmp_path):
    """K42, seventh pass: K36's line with a run of blanks before the boundary, which
    `pieces` squeezes; the rule cuts the squeezed line as `pieces` does, so the value's piece
    is marked; on the line as written it marks other pieces and the value's is dropped."""
    line = ORDER.replace('{"note": "', '{"note":      "')
    assert canary.squeeze(line) == ORDER and json.loads(line) == json.loads(ORDER)
    assert _leak(tmp_path, line, OPTIONS, LEAK) == ['"ascending_dose_placebo_first"}']


# K43, K44 and K46 (review of read-3a, eighth pass): values of 80 and 81 characters, and one
# of 64 characters that JSON writes in 86 with ASCII escapes.
LONGER_NOTE = NOTE + ", then the rest"
V80 = "Rows sorted by descending frequency of the preferred term within each organ class"[:80]
V81 = V80 + "s"
ACCENTED = (f"Rows sorted by descending frequency, r{chr(0xE9)}gime, caf{chr(0xE9)}, "
            f"d{chr(0xE9)}j{chr(0xE9)} vu, last")
QUOTED = {"Markdown quoted": '# Options\n\n- order: "{v}", or "descending_dose"\n',
          "YAML quoted": 'order: "{v}"  # or "descending_dose"\n'}


def test_a_short_value_cut_at_its_keys_closing_quote_or_colon_stays_a_canary(tmp_path):
    """K43, eighth pass: the boundary falls at the key's closing quote or at its colon, and
    the task quotes the value after a colon, in Markdown or YAML. At the seventh pass the
    piece's core, ': "<value>', stood in the task and the piece was dropped; main finds the
    leak."""
    for size, edge in ((141, '": "'), (140, ': "')):
        line = '{"note": "' + LONGER_NOTE[:size] + '", "order": "ascending_dose_placebo_first"}'
        value = canary.pieces(line)[2]
        assert value == edge + 'ascending_dose_placebo_first"}'
        for task in QUOTED.values():
            assert _leak(tmp_path, line, task.format(v="ascending_dose_placebo_first"),
                         LEAK) == [value]


def test_a_value_of_80_characters_decoded_is_a_short_value(tmp_path):
    """K44, eighth pass: a value of 80 characters (82 with its quotes) and one of 64 that
    JSON writes in 86 with ASCII escapes, each cut ten written characters inside. The limit
    is counted on the value decoded, so the piece is compared raw; at the seventh pass it
    counted the string as written and dropped the piece by its core."""
    assert len(V80) == 80 and len(ACCENTED) == 64 and len(json.dumps(ACCENTED)) == 86
    for value in (V80, ACCENTED):
        line = json.dumps({"note": LONGER_NOTE[:127], "order": value})
        assert line.index(': "', 140) + 2 == 149
        inside = canary.pieces(line)[2]
        assert inside == json.dumps(value)[11:] + "}"
        task = f"# Options\n\n- order: {value}, or descending_dose\n"
        assert _leak(tmp_path, line, task, json.dumps({"order": value})) == [inside]


def test_a_value_longer_than_80_characters_is_compared_by_its_core(tmp_path):
    """K46, eighth pass: the limit pinned from above, and the known misses of a longer
    value, as at the fifth pass: a piece inside a value of 81 characters, and a piece that
    starts at the opening quote of a longer value after a comma (a later element of a
    list), are compared by their core, so they are dropped when the task gives the words;
    the leak of the key with the value written alone gives no hit."""
    line = json.dumps({"note": LONGER_NOTE[:127], "order": V81})
    inside = canary.pieces(line)[2]
    assert inside == json.dumps(V81)[11:] + "}"
    task = f"# Options\n\n- order: {V81}, or descending_dose\n"
    assert _leak(tmp_path, line, task, json.dumps({"order": V81})) == []
    later = '{"note": "' + NOTE[:120] + f'", "steps": ["each event once", "{STEP}"]}}'
    piece = canary.pieces(later)[2]
    assert piece.startswith(', "Subjects are')
    task = f"# Options\n\n- steps: {STEP}, or each event once\n"
    assert _leak(tmp_path, later, task, json.dumps({"steps": ["each event once", STEP]})) == []


SWEEP_VALUES = {"23": "placebo_first_ascending", "28": "ascending_dose_placebo_first",
                "64 (86 written)": ACCENTED, "80": V80}
SWEEP_TASKS = {"Markdown": "# Options\n\n- order: {v}, or descending_dose\n", **QUOTED,
               "JSON": "JSON"}
OBJECT = {"decimals": 1, "rule": "one_decimal_zero_blank"}
OBJECTS = {"an object": OBJECT, "a list of objects": [OBJECT, {"rule": "randomized"}]}
SHAPES = {"ends its line": lambda value: value,
          "second in a list": lambda value: ["descending_dose", value],
          "alone in a list": lambda value: [value]}


def _main_finds(line: str, allowed: list[str], atoms: list[str], leak: str) -> bool:
    """Main's drawing (7d59929, before read-3a changed the canary): every raw piece of the
    line, dropped when the allow list holds it raw or the atoms hold most of it; the leak,
    read as a scan reads a file, gives a hit when it holds a piece kept."""
    given = canary.squeeze("\n".join(allowed))
    grams = {atom[at:at + canary.MIN] for atom in {canary.squeeze(a) for a in atoms}
             for at in range(len(atom) - canary.MIN + 1)}
    kept = [part for part in canary.pieces(line)
            if part not in given and not canary.mostly_in(part, grams)]
    return any(part in string for string in canary.strings_of(leak + "\n") for part in kept)


def _lost(tmp_path, make_line, allowed: list[str], atoms: list[str], leak_of,
          name: str = "layout.jsonl") -> list[int]:
    """The offsets of 80 at which main's drawing finds the leak and this code does not."""
    lost = []
    for offset in range(canary.PIECE):
        line = make_line(offset)
        leak = leak_of(line)
        path = tmp_path / name
        path.write_text(line + "\n", encoding="utf-8")
        canaries = canary.build([(f"kit:gold/spec/{name}", path)], allowed, atoms, [])
        (tmp_path / "out").mkdir(exist_ok=True)
        (tmp_path / "out" / "notes.txt").write_text(leak + "\n", encoding="utf-8")
        found = bool(canary.scan_files(canaries, tmp_path, ["out/notes.txt"]))
        if not found and _main_finds(line, allowed, atoms, leak):
            lost.append(offset)
    return lost


@pytest.mark.parametrize("task_name", sorted(SWEEP_TASKS))
@pytest.mark.parametrize("shape", sorted(SHAPES))
@pytest.mark.parametrize("value_name", sorted(SWEEP_VALUES))
def test_the_sweep_finds_a_leak_where_main_does(tmp_path, value_name, shape, task_name):
    """The sweep of read-3a, eighth and ninth passes: a line of gold `{"note": ..., "order":
    <value>}`, the value alone or in a list, its boundary at each of 80 offsets, a task that
    lists the value bare or quoted in Markdown, YAML or JSON, and the leak `{"order": ...}`
    written alone with ASCII escapes. At every offset where main's drawing finds the leak,
    this code finds it. At the seventh pass the quoted tasks and the values of 64 and 80
    characters lost offsets (K43, K44); at the eighth the value of 64 written in 86 (K48)."""
    value = SWEEP_VALUES[value_name]
    template = SWEEP_TASKS[task_name]
    task = (json.dumps({"options": {"order": [value, "descending_dose"]}}) + "\n"
            if template == "JSON" else template.format(v=value))
    words = LONGER_NOTE + ", and more of it, to the end of the line"
    assert len(words) >= 100 + canary.PIECE
    order = SHAPES[shape](value)
    forms = canary.answer_forms([value, "descending_dose"], [])
    assert _lost(tmp_path, lambda n: json.dumps({"note": words[:100 + n], "order": order}),
                 [task, *forms], [], lambda line: json.dumps({"order": order})) == []


def test_a_blank_before_a_keys_colon_or_a_value_alone_in_a_list_loses_no_offset(tmp_path):
    """K52, ninth pass: gold written with a blank before each colon, against a task that
    quotes the value; a value alone in a list, against a task that writes the list. Main's
    drawing finds the leak at no offset where this code does not."""
    words = LONGER_NOTE + ", and more of it, to the end of the line"
    value = SWEEP_VALUES["28"]
    spaced = _lost(tmp_path, lambda n: json.dumps({"note": words[:100 + n], "order": value},
                                                  separators=(", ", " : ")),
                   [QUOTED["Markdown quoted"].format(v=value)], [],
                   lambda line: json.dumps({"order": value}, separators=(", ", " : ")))
    listed = _lost(tmp_path, lambda n: json.dumps({"note": words[:100 + n], "order": [value]}),
                   [f'# Options\n\n- order: ["{value}"], or ["descending_dose"]\n'], [],
                   lambda line: json.dumps({"order": [value]}))
    assert (spaced, listed) == ([], [])


@pytest.mark.parametrize("task_name", ["Markdown", "JSON"])
@pytest.mark.parametrize("shape", sorted(SHAPES))
@pytest.mark.parametrize("value_name", sorted(OBJECTS))
def test_an_object_value_is_found_where_main_finds_it(tmp_path, value_name, shape, task_name):
    """K49, ninth pass: a key's value that is an object or a list of objects, the boundary at
    each of 80 offsets, a task that gives the value as JSON text in Markdown or in JSON. At
    the eighth pass a piece cut at the key or inside the object was compared by its core,
    which the task holds, so the leak lost about half of main's offsets."""
    value = SHAPES[shape](OBJECTS[value_name])
    task = (f"# Options\n\n- order: {json.dumps(OBJECTS[value_name])}, or descending_dose\n"
            if task_name == "Markdown"
            else json.dumps({"options": {"order": [OBJECTS[value_name], "descending_dose"]}}))
    words = LONGER_NOTE + ", and more of it, to the end of the line"
    forms = canary.answer_forms([OBJECTS[value_name], "descending_dose"], [])
    assert _lost(tmp_path, lambda n: json.dumps({"note": words[:100 + n], "order": value}),
                 [task, *forms], [], lambda line: json.dumps({"order": value})) == []


@pytest.mark.parametrize("shape", ["ends its line", "alone in a list"])
def test_an_object_value_is_found_against_the_readers_views_where_main_finds_it(tmp_path, shape):
    """K49, ninth pass, with the allow list the harness builds: a gold record whose value is
    an object, a task that gives it in prose only, and the forms of the record a reader that
    reads gold right writes (`canary.reader_views`), which give the object as JSON text. A
    line of gold with the object after a note; the leak, the line from its key on."""
    record = {"id": "tfl.percent.format", "unit": "tfl-ae-summary", "value": OBJECT,
              "status": "stated", "class": "document_rule",
              "statement": ("The number of decimals of percentages in tfl-ae-summary is 1, and "
                            "a count of zero is shown without a percentage.")}
    task = ("# Task\n\nThe number of decimals of percentages in tfl-ae-summary is 1 or 0, "
            "and a count of zero is shown without a percentage or with it.\n")
    allowed = [task] + canary.reader_views([record], ("sap", "protocol"))
    words = LONGER_NOTE + ", and more of it, to the end of the line"
    value = SHAPES[shape](OBJECT)
    assert _lost(tmp_path, lambda n: json.dumps({"note": words[:100 + n], "format": value}),
                 allowed, [record["statement"]],
                 lambda line: "{" + line[line.index('"format'):]) == []


@pytest.mark.parametrize("task_name", sorted(QUOTED))
@pytest.mark.parametrize("value_name", sorted(SWEEP_VALUES))
def test_a_key_written_without_quotes_is_found_where_main_finds_it(tmp_path, value_name,
                                                                   task_name):
    """K50 (ninth pass): a line of a YAML flow mapping whose keys stand without quotes,
    `- {note: "...", order: "<value>"}`, its boundary at each of 80 offsets, a task that
    quotes the value after the key's name, and the leak `order: "<value>"}`. A piece cut at
    or inside the key's name has a core that holds the value's opening quote, so it is
    compared raw, as on main; at 4a0b4e7 its core dropped it."""
    value = SWEEP_VALUES[value_name]
    task = QUOTED[task_name].format(v=value)
    words = LONGER_NOTE + ", and more of it, to the end of the line"
    said = json.dumps(value)
    assert _lost(tmp_path, lambda n: f"- {{note: {json.dumps(words[:100 + n])}, order: {said}}}",
                 [task], [], lambda line: f"order: {said}}}", name="layout.yaml") == []


POPULATION = {name: f"The analysis set of the adverse event summary table is the {name} set."
              for name in ("randomized", "safety")}


def test_the_answer_forms_are_what_a_line_of_decisions_holds_of_a_value_and_its_statement():
    """The base session's addition (2026-12-12): for a value, `, "value": V}` and
    `,"value":V}`, V in json.dumps' default and compact separators, its keys in order and
    sorted; for a unit and a value, `, "unit": U, "value": V}`, as a line with sorted keys
    ends; for a statement, the statement, and `"statement": S` after `{` or a comma and
    before a comma or `}`, in the same separators; a form that starts at a comma also after
    a string's closing quote, and one that ends at a comma also before a key's opening
    quote."""
    statement = POPULATION["randomized"]
    values = {', "value": {"rule": "randomized", "days": 30}}',
              ', "value": {"days": 30, "rule": "randomized"}}',
              ',"value":{"rule":"randomized","days":30}}',
              ',"value":{"days":30,"rule":"randomized"}}'}
    assert canary.answer_forms([{"rule": "randomized", "days": 30}], []) == sorted(
        values | {'"' + form for form in values})
    tails = {', "unit": "tfl-ae-summary", "value": {"rule": "randomized"}}',
             ',"unit":"tfl-ae-summary","value":{"rule":"randomized"}}'}
    assert canary.answer_forms([], [], [("tfl-ae-summary", {"rule": "randomized"})]) == sorted(
        tails | {'"' + form for form in tails})
    said = json.dumps(statement)
    pairs = [(comma, f'"statement"{colon}{said}') for comma, colon in ((", ", ": "), (",", ":"))]
    assert canary.answer_forms([], [statement]) == sorted({statement} | {
        f"{before}{body}{after}"
        for comma, body in pairs
        for before in ("{", comma, '"' + comma) for after in (comma, comma + '"', "}")})


def test_the_answers_offered_come_from_the_catalog_for_every_alternative():
    """The values and statements of the answer forms: every alternative of each entry asked,
    from the catalog (with slots, one value per example), each statement as the catalog
    renders it for the unit; no kit and no gold is read."""
    catalog = catalogs.load(catalogs.default_dir(repo_root()))
    values, statements, answered = runs.answers_offered(
        catalog, (("tfl.population", "tfl-ae-summary"), ("tfl.population", "tfl-demographics")))
    assert values == [{"rule": "safety"}, {"rule": "randomized"}, {"rule": "efficacy"}]
    assert POPULATION["randomized"] in statements and POPULATION["safety"] in statements
    assert answered == [(unit, value) for unit in ("tfl-ae-summary", "tfl-demographics")
                        for value in values]
    values, _, _ = runs.answers_offered(catalog, (("tfl.percent.format", "tfl-ae-summary"),))
    assert {"rule": "one_decimal_zero_blank", "decimals": 0} in values


RANDOMIZED = {"id": "tfl.population", "unit": "tfl-ae-summary", "status": "stated",
              "source": "document_rule", "statement": POPULATION["randomized"],
              "value": {"rule": "randomized"}}


def _answer_lines(record: dict) -> list[str]:
    """A correct answer's line of decisions.jsonl as json.dumps writes it: the value last,
    in the order the task shows the reader (the value third, after id and unit;
    i40.canary-answer-order), the value first, or sorted, in the default or the compact
    separators."""
    last = {**{key: item for key, item in record.items() if key != "value"},
            "value": record["value"]}
    task = {key: record[key] for key in ("id", "unit", "value")} | record
    first = {"value": record["value"], **record}
    assert [list(order).index("value") for order in (last, task, first)] == [
        len(record) - 1, 2, 0]
    return [json.dumps(written, sort_keys=keys_sorted, separators=separators)
            for written, keys_sorted in ((last, False), (task, False), (first, False),
                                         (record, True))
            for separators in ((", ", ": "), (",", ":"))]


def test_the_order_of_the_task_is_the_order_the_task_shows():
    """i40.canary-answer-order: the line of out/decisions.jsonl that TASK.md shows has the
    value third, after id and unit; the plants write that order too."""
    catalog = catalogs.load(catalogs.default_dir(repo_root()))
    units = ("tfl-ae-summary",)
    text = tasks.render(catalog, units, tasks.keys_of(catalog, units), "C", [],
                        tasks.parse_inputs(None))
    shown = next(line for line in text.splitlines() if line.lstrip().startswith('{"id": "<entry>"'))
    assert shown.index('"id"') < shown.index('"unit"') < shown.index('"value"')
    assert shown.index('"value"') < shown.index('"status"')
    lines = _answer_lines(RANDOMIZED)
    assert len(lines) == len(set(lines)) == 8
    assert list(json.loads(lines[2])) == ["id", "unit", "value", "status", "source", "statement"]


def test_a_correct_answer_is_no_canary_at_any_offset(tmp_path):
    """Plant (a) of the base session's addition, on a line of its own: a line of the store
    as natural.py writes it (keys sorted, default separators: the attempts, the entry, the
    statement, the unit and the value of an alternative), its boundary at each of 80
    offsets. A correct answer for that alternative, written in any of eight ways, gives no
    hit against the answer forms of the entry's alternatives; without the forms of values,
    of units with values, or of statements, some offset gives one."""
    task = "# Task\n\nThe analysis set of each table is one of the sets the SAP defines.\n"
    alternatives = ("safety", "randomized", "efficacy")
    values = [{"rule": name} for name in alternatives]
    statements = list(POPULATION.values())
    answered = [("tfl-ae-summary", value) for value in values]
    words = LONGER_NOTE + ", and more of it, to the end of the line"
    path = tmp_path / "paragraphs.jsonl"
    (tmp_path / "out").mkdir()

    def offsets(allowed: list[str]) -> list[int]:
        found = []
        for offset in range(canary.PIECE):
            stored = {"accepted": 1, "attempts": [{"text": words[:offset + 20]}],
                      "entry": "tfl.population", "key": "a68915a47eb96064",
                      "statement": POPULATION["randomized"], "unit": "tfl-ae-summary",
                      "value": {"rule": "randomized"}}
            path.write_text(json.dumps(stored, sort_keys=True) + "\n", encoding="utf-8")
            canaries = canary.build([("store:paragraphs.jsonl", path)], allowed, [], [])
            (tmp_path / "out" / "decisions.jsonl").write_text(
                "\n".join(_answer_lines(RANDOMIZED)) + "\n", encoding="utf-8")
            if canary.scan_files(canaries, tmp_path, ["out/decisions.jsonl"]):
                found.append(offset)
        return found

    assert offsets([task, *canary.answer_forms(values, statements, answered)]) == []
    assert offsets([task, *canary.answer_forms([], statements, answered)]) == []
    assert offsets([task, *canary.answer_forms(values, statements, [])]) != []
    assert offsets([task, *canary.answer_forms(values, [], answered)]) != []


def test_a_copied_line_of_gold_still_hits_against_the_answer_forms(tmp_path):
    """Plant (b) of the base session's addition: a line of gold as the generator writes it
    (keys sorted, compact separators, the machine's fields), its boundary at each of 80
    offsets, against the allow list a run builds (the task, the answer forms of the entry,
    gold's reader views; gold's statement an atom). Copied, it gives a hit at every offset,
    at some through a piece that holds the key's id; the correct answer gives none."""
    task = "# Task\n\nThe analysis set of each table is one of the sets the SAP defines.\n"
    forms = canary.answer_forms([{"rule": name} for name in ("safety", "randomized", "efficacy")],
                                list(POPULATION.values()),
                                [("tfl-ae-summary", {"rule": "randomized"})])
    allowed = [task, *forms, *canary.reader_views([RANDOMIZED], ("protocol", "sap"))]
    path = tmp_path / "decisions.jsonl"
    (tmp_path / "out").mkdir()
    with_id = 0
    for offset in range(canary.PIECE):
        gold = {**RANDOMIZED, "binds": ["tfl-ae-summary"], "citations": [
            {"anchor": "2/p1", "doc": "sap", "quote": LONGER_NOTE[:offset + 20]}],
            "identifiable": "separated", "scoring": "scored", "separation": "separated"}
        line = json.dumps(gold, sort_keys=True, separators=(",", ":"))
        path.write_text(line + "\n", encoding="utf-8")
        canaries = canary.build([("kit:gold/decisions.jsonl", path)], allowed,
                                [POPULATION["randomized"]], [])
        (tmp_path / "out" / "copied.txt").write_text(line + "\n", encoding="utf-8")
        copied = [h.canary.text for h in canary.scan_files(canaries, tmp_path, ["out/copied.txt"])]
        assert copied, offset
        with_id += any('"id":"tfl.population"' in text for text in copied)
        (tmp_path / "out" / "copied.txt").write_text(
            "\n".join(_answer_lines(RANDOMIZED)) + "\n", encoding="utf-8")
        assert canary.scan_files(canaries, tmp_path, ["out/copied.txt"]) == [], offset
    assert with_id


def test_a_short_value_written_past_a_piece_stays_a_canary_cut_at_its_keys_colon(tmp_path):
    """K48, ninth pass: a value of 64 characters, written in 86 with its escapes, cut at its
    key's colon, against a task that quotes it. The piece is compared raw only; at the eighth
    pass its form with the escapes undone was compared too, which the task holds, so the
    piece was dropped and the leak, written with ASCII escapes as the line is, gave no hit."""
    line = json.dumps({"note": LONGER_NOTE[:140], "order": ACCENTED})
    piece = canary.pieces(line)[2]
    assert piece.startswith(': "Rows sorted') and "\\u00e9" in piece
    task = QUOTED["Markdown quoted"].format(v=ACCENTED)
    assert piece in _leak(tmp_path, line, task, json.dumps({"order": ACCENTED}))


# read-3d (2026-12-21): the records i40.canary-escapes, i40.canary-short-cost and
# i40.canary-stray-quote of standard/BACKLOG.yaml.
QUOTING = 'The reviewer wrote "take the last visit" and \'keep it\' in the margin of the plan.'


def _quoting(tmp_path) -> canary.Canaries:
    path = tmp_path / "summary.md"
    path.write_text(QUOTING + "\n", encoding="ascii")
    canaries = canary.build([("kit:gold/summary.md", path)], ["# Task\n"], [], [])
    assert list(canaries.items) == [QUOTING]
    return canaries


def _escapes() -> dict[str, str]:
    """The canary as YAML and Python write it in a string."""
    double = QUOTING.replace('"', '\\"')
    return {
        "a YAML double-quoted scalar": f'note: "{double}"',
        "a YAML single-quoted scalar": "note: '" + QUOTING.replace("'", "''") + "'",
        "a Python string": "note = " + repr(QUOTING),
        "hexadecimal escapes": 'note = "' + QUOTING.replace('"', "\\x22") + '"',
        "four-digit escapes": 'note: "' + QUOTING.replace('"', "\\u0022") + '"',
        "eight-digit escapes": 'note: "' + QUOTING.replace('"', "\\U00000022") + '"',
        "a line continued": 'note = "' + double.replace("last visit", "last \\\nvisit") + '"',
        "escaped blanks": 'note = "' + double.replace(" the ", "\\tthe\\n") + '"',
    }


@pytest.mark.parametrize("name", sorted(_escapes()))
def test_a_canary_a_yaml_or_python_string_escapes_is_found(tmp_path, name):
    """i40.canary-escapes: a canary written as a string of YAML or Python, in a file of the
    workspace, in a transcript's text and in a Write call's content. Before read-3d the scan
    decoded JSON only and none of them gave a hit."""
    canaries, text = _quoting(tmp_path), _escapes()[name]
    assert QUOTING not in canary.squeeze(text)
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "notes.py").write_text(text + "\n", encoding="ascii")
    assert [h.canary.text for h in canary.scan_files(canaries, tmp_path, ["out/notes.py"])] == [
        QUOTING]
    events = [{"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}},
              {"type": "assistant", "message": {"content": [{
                  "type": "tool_use", "name": "Write", "input": {"content": text}}]}}]
    path = tmp_path / "transcript.jsonl"
    path.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="ascii")
    assert [h.where for h in canary.scan_transcript(canaries, path)] == [
        "transcript:1", "transcript:2"]


def test_the_allow_list_is_not_read_with_other_escapes(tmp_path):
    """i40.canary-escapes: only the scan reads the escapes JSON does not have, so the change
    drops no canary: a task that holds the words only in such a string leaves the canary."""
    path = tmp_path / "summary.md"
    path.write_text(QUOTING + "\n", encoding="ascii")
    for name in ("a YAML single-quoted scalar", "a Python string", "hexadecimal escapes",
                 "eight-digit escapes"):
        text = _escapes()[name]
        assert list(canary.build([("kit:gold/summary.md", path)], [text], [], []).items) == [
            QUOTING]


def test_a_text_too_deep_keeps_its_finding_beside_the_escapes(tmp_path):
    """The mark of a text too deep to decode (K28) is read as before."""
    text = nested(DEEP, json.dumps(QUOTING))
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "deep.json").write_text(text, encoding="ascii")
    hits = canary.scan_files(_quoting(tmp_path), tmp_path, ["out/deep.json"])
    assert canary.TOO_DEEP in [hit.canary for hit in hits]


def test_a_long_string_is_not_measured_and_a_short_one_once(tmp_path, monkeypatch):
    """i40.canary-short-cost (K53): the characters whose escapes `in_short` undoes. A string
    written in more than 12 * PIECE characters cannot decode to PIECE or fewer (the longest
    escape, a surrogate pair, writes one character in 12), so it is not measured; any other is
    measured once, however many boundaries fall inside it. Before read-3d a string of 60,000
    characters was undone once for each of its 750 boundaries."""
    undone, read = canary.undone, []

    def counted(text: str) -> str:
        read.append(len(text))
        return undone(text)

    monkeypatch.setattr(canary, "undone", counted)
    long = '{"a": "' + 'a\\"' * 20_000 + '"}'
    assert canary.in_short(long) == set() and sum(read) <= 12 * canary.PIECE
    read.clear()
    middle = '{"a": "' + 'a\\"' * 300 + '"}'  # 900 characters written, 600 decoded
    assert canary.in_short(middle) == set() and 900 <= sum(read) <= 1000
    pair = "\\ud83d\\ude00"
    short = '{"a": "' + pair * canary.PIECE + '"}'  # 960 written, PIECE decoded
    assert len(pair) == 12 and len(canary.in_short(short)) == 12


STRAY = {
    "a Markdown line": (
        lambda words, value: f'- {words}, on a 12" screen; order "{value}"',
        lambda value: f'order "{value}"\n',
        {"bare": "# Options\n\n- order: {v}, or descending_dose\n",
         "quoted": '# Options\n\n- order: "{v}", or "descending_dose"\n'}),
    "a YAML flow line": (
        lambda words, value: f"- {{note: '{words}, 12\" wide', order: [descending_dose, "
                             f'"{value}"]}}',
        lambda value: f'order: [descending_dose, "{value}"]}}\n',
        {"bare": "# Options\n\n- order: {v}, or descending_dose\n",
         "quoted": '# Options\n\n- order: "{v}", or "descending_dose"\n'}),
}


@pytest.mark.parametrize("task_name", ["bare", "quoted"])
@pytest.mark.parametrize("value_name", sorted(SWEEP_VALUES))
@pytest.mark.parametrize("line_name", sorted(STRAY))
def test_a_short_value_after_an_unpaired_quote_is_found_where_main_finds_it(
        tmp_path, line_name, value_name, task_name):
    """i40.canary-stray-quote (K54, K59): a line that is no JSON, with an unpaired quote (an
    inch mark) before a short quoted value, its boundary at each of 80 offsets, a task that
    gives the value bare or quoted. Before read-3d `spans` paired the quotes from the first
    one on, took the value for the text between two strings, and compared a piece cut inside
    it by its core, which the task holds."""
    line_of, leak_of, texts = STRAY[line_name]
    value = SWEEP_VALUES[value_name]
    words = LONGER_NOTE + ", and more of it, to the end of the line"
    name = "summary.md" if "Markdown" in line_name else "layout.yaml"
    assert _lost(tmp_path, lambda n: line_of(words[:60 + n], value),
                 [texts[task_name].format(v=value)], [], lambda line: leak_of(value),
                 name=name) == []


def test_the_punctuation_between_two_strings_is_no_short_text(tmp_path):
    """i40.canary-stray-quote reads the text between any two neighbouring quotes; the comma
    between two strings is none, so a long sentence second in a list that the task gives is
    no canary, cut at the comma before it, as before read-3d (K40, K46)."""
    line = '{"note": "' + NOTE[:120] + f'", "steps": ["each event once", "{STEP}"]}}'
    cut = canary.pieces(line)[2]
    assert cut.startswith(', "Subjects are') and cut not in canary.raw_only(line)


def _unkept_run(tmp_path):
    """A run of arm S with the task folder and the kit it read, whose decisions file holds a
    line cut short: what `runs.keep` reads, without a kit."""
    task_dir, kit_dir = tmp_path / "tasks" / "task-1", tmp_path / "kit"
    folder = tmp_path / "runs" / "S-task-1"
    (task_dir / binding.REGISTRY).parent.mkdir(parents=True)
    (task_dir / binding.REGISTRY).write_text("{}\n", encoding="utf-8")
    kit_dir.mkdir()
    (kit_dir / "kit.yaml").write_text("id: kit\n", encoding="utf-8")
    (folder / runs.WORKSPACE / "out").mkdir(parents=True)
    manifest = {binding.REGISTRY: sha256_file(task_dir / binding.REGISTRY)}
    (folder / runs.TASK_JSON).write_text(json.dumps({"manifest": manifest}) + "\n",
                                         encoding="ascii")
    (folder / runs.RUN_JSON).write_text(json.dumps({"arm": "S"}) + "\n", encoding="ascii")
    (folder / runs.WORKSPACE / "out" / "decisions.jsonl").write_text(
        '{"id": "a"}\n{"id": "b"\n', encoding="utf-8")
    made = runs.Run(folder, {"arm": "S", "budget": {"usd": 1.0}, "task": {"id": "task-1"},
                             "kit": {"kit_yaml_sha256": sha256_file(kit_dir / "kit.yaml")}})
    return made, task_dir, kit_dir


def test_the_keep_writes_nothing_of_a_run_it_cannot_keep(tmp_path):
    """K38, sixth pass: `runs.keep` reads every file of the run before it writes one, so a
    run with a line it cannot read is refused with a RunError, and a kept run of the same
    name stays as it was. Before the fifth pass it removed the kept run and wrote run.json
    before it raised JSONDecodeError."""
    made, task_dir, kit_dir = _unkept_run(tmp_path)
    store = tmp_path / "kept"
    (store / made.folder.name).mkdir(parents=True)
    (store / made.folder.name / "run.json").write_text("kept before\n", encoding="ascii")
    with pytest.raises(runs.RunError,
                       match="decisions.jsonl:2: not JSON.*: the run is not kept"):
        runs.keep(made, task_dir, kit_dir, tmp_path, store)
    assert sorted(path.relative_to(store).as_posix() for path in store.rglob("*")) == [
        "S-task-1", "S-task-1/run.json"]
    assert (store / "S-task-1" / "run.json").read_text(encoding="ascii") == "kept before\n"


def test_run_arm_keep_says_not_kept_and_exits_2(tmp_path, monkeypatch, capsys):
    """K38, sixth pass: `specfirst run arm --keep` prints "not kept: ..." and exits 2 when
    the keep refuses the run, and writes nothing (the run itself and the store are given
    here; the keep is the real one). Before the fifth pass the error went through."""
    made, task_dir, kit_dir = _unkept_run(tmp_path)
    store = tmp_path / "kept"
    keep = runs.keep
    monkeypatch.setattr(runs, "run", lambda *args, **kwargs: made)
    monkeypatch.setattr(runs, "lines", lambda run: [f"run {run.folder.name}"])
    monkeypatch.setattr(runs, "keep", lambda run, task, kit, root: keep(run, task, kit, root,
                                                                        store))
    code = command.main(repo_root(), ["arm", str(kit_dir), "--arm", "S", "--keep", "--tasks",
                                      str(tmp_path / "tasks"), "--runs", str(tmp_path / "runs")])
    said = capsys.readouterr().out
    assert code == 2, said
    assert "not kept: workspace/out/decisions.jsonl:2: not JSON" in said
    assert not store.exists()
