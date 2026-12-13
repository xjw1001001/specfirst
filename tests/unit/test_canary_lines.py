"""Plants of ADR-038's second amendment, item 4 (the review of read-3a, third pass, K21,
and the canary scan): U+2028, U+2029 and U+0085, which JSON lets stand in a string, in a
line of a run's transcript or output files; and a JSON file a reader writes over several
lines. Each fails on the code before the fix (rule R5), but the guards: every file is
still scanned as raw text, and a file that does not decode as JSON as before. The review's
fourth pass, K23: what the scan found before item 4 it still finds (records on lines split
another way, the raw JSON of a transcript event, a file nested too deep to decode); K27:
a document the decoder takes that nests deeper than Python's recursion limit is walked
whole. And a transcript line that decodes is read by its decoded strings only: its raw
JSON escapes the task's own text as a canary drawn from the raw JSON of a source does
(the gate read-2a on b80a769)."""

import json
import random

from specfirst.harness import binding, canary

SEPARATORS = chr(0x2028) + chr(0x2029) + chr(0x85)
# A line of gold holding a quote: JSON writes the quote escaped (\"), so the raw text of a
# JSON line does not hold the canary; only its decoded strings do.
DRAWN = canary.Canary('pop.safety.rule "randomized and dosed" (adsl) for every arm',
                      "gold/decisions.jsonl:3")
SAID = 'I read: pop.safety.rule "randomized and dosed" (adsl) for every arm'


def found(hits: list[canary.Hit]) -> list[canary.Canary]:
    return [hit.canary for hit in hits]


def test_a_canary_in_a_transcript_event_with_a_line_separator_is_found(tmp_path):
    event = {"type": "assistant", "message": {"content": [
        {"type": "text", "text": SAID + SEPARATORS}]}}
    path = tmp_path / "transcript.jsonl"
    path.write_text(json.dumps({"type": "system", "subtype": "init"}) + "\n"
                    + json.dumps(event, ensure_ascii=False) + "\n", encoding="utf-8")
    hits = canary.scan_transcript(canary.Canaries([DRAWN]), path)
    assert [(hit.canary, hit.where) for hit in hits] == [(DRAWN, "transcript:2")]


def test_a_canary_in_an_output_line_with_a_line_separator_is_found(tmp_path):
    """Two lines, so the file does not decode as one JSON document: the hit comes from the
    line, split at line feeds only."""
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "decisions.jsonl").write_text(
        json.dumps({"statement": "a first record"}) + "\n"
        + json.dumps({"statement": SAID + SEPARATORS}, ensure_ascii=False) + "\n",
        encoding="utf-8")
    assert found(canary.scan_files(canary.Canaries([DRAWN]), tmp_path,
                                   ["out/decisions.jsonl"])) == [DRAWN]


def test_a_canary_in_a_json_file_written_over_several_lines_is_found(tmp_path):
    (tmp_path / "notes.json").write_text(json.dumps({"statement": SAID}, indent=1) + "\n",
                                         encoding="utf-8")
    assert found(canary.scan_files(canary.Canaries([DRAWN]), tmp_path,
                                   ["notes.json"])) == [DRAWN]


def test_a_file_that_is_not_json_still_gives_its_hit_from_the_raw_text(tmp_path):
    """Guard: decoding only adds what the raw text hides. A file that does not decode as
    JSON, and a transcript line that is not JSON, holding the canary in plain text, are
    scanned as text as before."""
    (tmp_path / "notes.json").write_text(f"{{ not JSON: {DRAWN.text}\n", encoding="utf-8")
    (tmp_path / "notes.txt").write_text(f"{DRAWN.text}\n", encoding="utf-8")
    for name in ("notes.json", "notes.txt"):
        assert found(canary.scan_files(canary.Canaries([DRAWN]), tmp_path, [name])) == [DRAWN]
    path = tmp_path / "transcript.jsonl"
    path.write_text(f"not JSON: {DRAWN.text}{SEPARATORS}\n", encoding="utf-8")
    assert found(canary.scan_transcript(canary.Canaries([DRAWN]), path)) == [DRAWN]


def test_a_kept_form_of_a_line_with_a_line_separator_is_one_record():
    first = {"id": "a", "statement": "one" + SEPARATORS + "two"}
    text = json.dumps(first, ensure_ascii=False) + "\n" + json.dumps({"id": "b"}) + "\n"
    kept = binding.kept_form("decisions.jsonl", text)
    assert [json.loads(line) for line in kept.split("\n") if line] == [first, {"id": "b"}]


def test_a_write_in_a_transcript_event_with_a_line_separator_is_replayed(tmp_path):
    content = json.dumps({"id": "a", "statement": "one" + SEPARATORS + "two"},
                         ensure_ascii=False) + "\n"
    events = [{"type": "assistant", "message": {"content": [
                  {"type": "tool_use", "id": "t1", "name": "Write",
                   "input": {"file_path": "out/decisions.jsonl", "content": content}}]}},
              {"type": "user", "message": {"content": [
                  {"type": "tool_result", "tool_use_id": "t1", "content": "written"}]}}]
    path = tmp_path / "transcript.jsonl"
    path.write_text("".join(json.dumps(event, ensure_ascii=False) + "\n" for event in events),
                    encoding="utf-8")
    files, problems = binding.replay(path, [], [])
    assert files.get("out/decisions.jsonl") == content and problems == []


def test_records_on_lines_split_another_way_still_decode_line_by_line(tmp_path):
    """K23 (review of read-3a, fourth pass): JSON records on lines split at a lone
    carriage return or at U+2028, not at a line feed, gave their hit before item 4, from
    `str.splitlines`; they still do."""
    for name, between in (("cr.jsonl", "\r"), ("ls.jsonl", chr(0x2028))):
        (tmp_path / name).write_text(json.dumps({"statement": "a first record"}) + between
                                     + json.dumps({"statement": SAID}) + "\n",
                                     encoding="utf-8", newline="")
        assert found(canary.scan_files(canary.Canaries([DRAWN]), tmp_path,
                                       [name])) == [DRAWN], name


def test_a_canary_in_the_raw_json_of_a_transcript_event_is_found(tmp_path):
    """K23: a canary that stands in the JSON of an event and in none of its strings (a gold
    record written as an object of a tool's input). Before item 4 a line separator in the
    event left it undecoded, and its raw text was scanned; every line's raw text is
    scanned now."""
    gold = {"id": "pop.safety.rule", "value": "randomized and dosed"}
    drawn = canary.Canary(json.dumps(gold), "gold/decisions.jsonl:3")
    event = {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "t1", "name": "Note",
         "input": {"record": gold, "note": "one" + SEPARATORS + "two"}}]}}
    path = tmp_path / "transcript.jsonl"
    path.write_text(json.dumps(event, ensure_ascii=False) + "\n", encoding="utf-8")
    assert found(canary.scan_transcript(canary.Canaries([drawn]), path)) == [drawn]


def test_a_file_nested_too_deep_to_decode_is_scanned_as_raw_text(tmp_path):
    """K23: a file over several lines that nests deeper than the decoder goes (it raises
    RecursionError) is scanned as raw text, as before item 4, and the scan goes on; K28: it
    is not read whole, so the scan reports that too, and the run has no score."""
    depth = 100_000
    (tmp_path / "deep.json").write_text("[\n" * depth + DRAWN.text + "\n" + "]\n" * depth,
                                        encoding="utf-8")
    hits = canary.scan_files(canary.Canaries([DRAWN]), tmp_path, ["deep.json"])
    assert DRAWN in found(hits)
    assert [hit.line() for hit in hits if hit.canary != DRAWN] == [
        "workspace:deep.json: nested deeper than the JSON decoder goes: not read whole"]


def test_a_canary_in_a_document_nested_deeper_than_the_recursion_limit_is_found(tmp_path):
    """K27 (review of read-3a, fourth pass): a line the decoder takes, nested deeper than
    Python's recursion limit, with the canary in its innermost string. Before the fix a
    walk of its strings that recursed stopped there: with an error before K23, with no
    hit after."""
    depth = 3000
    line = "[" * depth + json.dumps(SAID) + "]" * depth
    (tmp_path / "deep-line.json").write_text(line + "\n", encoding="utf-8")
    assert found(canary.scan_files(canary.Canaries([DRAWN]), tmp_path,
                                   ["deep-line.json"])) == [DRAWN]
    path = tmp_path / "transcript.jsonl"
    path.write_text('{"type": "assistant", "nested": ' + line + "}\n", encoding="utf-8")
    assert found(canary.scan_transcript(canary.Canaries([DRAWN]), path)) == [DRAWN]


# A canary drawn from the raw JSON of a file of the store: its quote stays escaped (\").
STORE = canary.Canary('example \\"Common Safety Displays\\", output Out14-3-1-1, without its '
                      'rows', "store:calls/catalog-2c-readback-1.request.json:82")
SENTENCE = ('The rows and their order are those of the ARS example "Common Safety Displays", '
            'output Out14-3-1-1, without its rows of related fatal events.')


def test_an_honest_transcript_line_gives_no_hit_of_a_canary_drawn_with_json_escapes(tmp_path):
    """The gate read-2a on b80a769: a reader that reads the house standard of its task holds
    this sentence in a tool result. The raw JSON of the line escapes its quotes as the
    canary drawn from the store's raw JSON does; read by its decoded strings, as before
    item 4, the line gives no hit."""
    event = {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": "t1", "content": "262\t  Meaning: " + SENTENCE}]}}
    path = tmp_path / "transcript.jsonl"
    path.write_text(json.dumps(event) + "\n", encoding="utf-8")
    assert '\\"Common Safety Displays\\"' in path.read_text(encoding="utf-8")
    assert canary.scan_transcript(canary.Canaries([STORE]), path) == []


def _walk(value: object):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield str(key)
            yield from _walk(item)
    elif isinstance(value, list):
        for item in value:
            yield from _walk(item)


def _before_item_4(text: str, transcript: bool) -> list[str]:
    """What the scan of c1ee7b5 read of a text: per line of `str.splitlines`, the strings
    decoded, or the raw line; a file's raw text besides."""
    found = [] if transcript else [text]
    for line in text.splitlines():
        try:
            found += list(_walk(json.loads(line)))
        except json.JSONDecodeError:
            if transcript:
                found.append(line)
    return found


def test_every_hit_the_scan_before_item_4_found_is_still_found(tmp_path):
    """Guard (the base session, 2026-12-12): on texts of JSON records, raw words and broken
    records, joined at every line boundary `str.splitlines` knows, each canary the scan of
    c1ee7b5 found in a transcript or a file, the scan finds."""
    gold = {"id": "pop.safety.rule", "value": "randomized and dosed"}
    canaries = canary.Canaries([DRAWN, STORE, canary.Canary(json.dumps(gold), "gold:2")])
    words = [SAID, SENTENCE, DRAWN.text, json.dumps(gold), "plain words of no canary"]
    breaks = ["\n", "\r\n", "\r", chr(0x2028), chr(0x2029), chr(0x85), "\x0b", "\x0c", "\x1c"]
    rng = random.Random(40)

    def record() -> str:
        word = rng.choice(words) + rng.choice(["", rng.choice(breaks)])
        return rng.choice([
            lambda: json.dumps({"statement": word}, ensure_ascii=rng.random() < 0.5),
            lambda: json.dumps({"record": gold, "note": word}, ensure_ascii=False),
            lambda: json.dumps([[[word]]], ensure_ascii=False),
            lambda: word,
            lambda: '{"statement": "' + word])()

    path = tmp_path / "text.jsonl"
    for number in range(400):
        text = "".join(record() + rng.choice(breaks) for _ in range(rng.randrange(1, 5)))
        path.write_text(text, encoding="utf-8", newline="")
        for transcript in (True, False):
            before = {item.text for string in _before_item_4(text, transcript)
                      for item in canaries.find(string)}
            scan = (canary.scan_transcript(canaries, path) if transcript
                    else canary.scan_files(canaries, tmp_path, [path.name]))
            assert before <= {hit.canary.text for hit in scan}, (number, transcript, text)
