"""Plants of the K28 change of read-3a (ADR-038, second amendment, item 4, as the base
session approved it on 2026-12-12): K28, a text nested deeper than the JSON decoder goes is
not read whole, so the scan reports it and the run has no score, and no reader of a run
stops on it; and i40.canary-forms: the canaries of a JSON source are drawn from its decoded
strings and its raw pieces that hold no escape, the allow list is compared decoded as well,
and every scan finds a canary in its decoded and its JSON-escaped form (review of read-3a,
fourth pass, K29). Each fails on the code before the change (rule R5), but the guards. The
deep texts are built here and written only to pytest's tmp_path."""

import json
import sys

from specfirst.harness import adapter, binding, canary, outputs, record, runs

DEEP = 100_000  # deeper than the decoder goes (about 10,000 levels on CPython 3.12)
BETWEEN = 5_000  # deeper than Python's recursion limit, within the decoder's
TOO_DEEP = "nested deeper than the JSON decoder goes"
DRAWN = canary.Canary('pop.safety.rule "randomized and dosed" (adsl) for every arm',
                      "gold/decisions.jsonl:3")
SAID = 'I read: pop.safety.rule "randomized and dosed" (adsl) for every arm'
# SAID as a JSON string whose quotes are written ": neither its raw text nor the form
# json.dumps gives (\") holds the canary; only decoding does.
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


def test_a_text_between_the_two_limits_gives_its_hit(tmp_path):
    """Guard (the base session's edit 1): a text the decoder takes but nested deeper than
    Python's recursion limit gives its hit, never a crash and never a clean scan, as a
    transcript line and as a workspace file. The walk keeps a stack of its own (K27)."""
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


def test_a_sentence_the_task_gives_is_no_canary_in_any_form(tmp_path):
    """i40.canary-forms (K29): the canaries drawn from that line of the store, against an
    allow list that holds the house standard. Before the change a piece holding \\" stayed
    a canary, and the honest reader of the house standard gave it a hit wherever raw text
    is read: a transcript line `str.splitlines` breaks, a transcript line that does not
    decode, a workspace JSON file that quotes the sentence. It gives none in any of them,
    nor in a line that decodes."""
    canaries = canary.build(_store(tmp_path), [TASK], [], [])
    assert not [item.text for item in canaries.items.values() if "\\" in item.text]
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
    """i40.canary-forms: a string of a JSON source that the task does not give is a canary
    as it reads decoded, and no canary keeps a JSON escape."""
    path = tmp_path / "gold.json"
    path.write_text(json.dumps({"note": SAID}, indent=1) + "\n", encoding="utf-8")
    drawn = canary.drawn([("kit:gold.json", path)])
    assert SAID in drawn and not [text for text in drawn if "\\" in text]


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
