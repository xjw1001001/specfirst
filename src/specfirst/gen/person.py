"""A person's standard inputs of a kit (issue #51; docs/decisions/ADR-031.md, decision 6).

    inputs/person/outputs.yaml   the outputs the study plans, by output ID
    inputs/person/start.yaml     the answers to the fixed questions asked before a run

In a real study a person gives the reader more than documents before it
starts: the list of planned outputs, and answers to a few questions. Both
are specified before the data are seen (ICH E9, section 5.1; ICH E3, the
list of tables of a report; CDISC ARS v1, `mainListOfContents`). A task of
the input set `person` holds these two files; a task of the set `docs` does
not (specfirst.harness.task).

For a generated kit they come from gold by a fixed rule, and they may hold
only what a person states before the analysis, never a derived value:

    outputs     the outputs of the kit whose gold decision `tfl.output.include`
                is `included`, each with its output ID and its table family. The
                ID has the form of issue #38 (`specfirst.outputid` of the score
                track): `<family>[<axis>=<value>]...`. A generated kit has no
                variant key, so an ID is its family, the unit
    comparator  the code of the arm whose intervention is the placebo
                comparator of the design, or `none`
    analysis_sets   the names of the analysis populations the design plans
    data_cut    the cutoff date the design states, or `none`: the analysis is
                made when the study has ended (every PG-FIX design)

The questions are a closed list (`QUESTIONS`), and an answer has a closed
form: an arm code of the design, names of a closed list, a date or `none`.
A count, a statistic or a date read from the records has no place in them.
`problems` holds the two files of a kit against the rule (the check of the
generator, `specfirst.gen.kits.check`): a file with another key, another
question, or a value the design does not state is refused.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from specfirst.gen import design as designs

FORMAT = 1
FOLDER = "inputs/person"
OUTPUTS = f"{FOLDER}/outputs.yaml"
START = f"{FOLDER}/start.yaml"
FILES = {"outputs": OUTPUTS, "start": START}
INCLUDE = "tfl.output.include"
INCLUDED = "included"
NONE = "none"
DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
# The output ID of issue #38: a family, then the axes of a variant that have a value, each
# once, in this order. The module of the score track that owns the form is not on main
# yet; this is its syntax, held here until it is.
FAMILY = re.compile(r"^(custom:)?[a-z][a-z0-9-]*$")
AXES = ("subset", "population", "period", "cut", "component")
AXIS = re.compile(r"\[([a-z]+)=([a-z0-9][a-z0-9-]*)\]")
HEADERS = {
    "outputs": ("# The outputs the study plans, as the person who runs the study lists them\n"
                "# before the analysis (ICH E3, section 14; CDISC ARS, mainListOfContents).\n"),
    "start": ("# The answers of the person who runs the study to the questions asked before a\n"
              "# run. Each is stated before the analysis; none is computed from the data.\n"),
}


@dataclass(frozen=True)
class Question:
    id: str
    text: str
    form: str  # arm | sets | date


# The fixed list of questions asked before a run (ADR-031, decision 6; a scope choice of
# the owner). An answer is a statement of the design, in the closed form of its question.
QUESTIONS = (
    Question("comparator", "Which arm is the comparator of the study? Its arm code, or "
             "none.", "arm"),
    Question("analysis_sets", "Which analysis sets does the study plan? Their names.", "sets"),
    Question("data_cut", "At which data cutoff date is the analysis made? A date, or none: "
             "the analysis is made when the study has ended.", "date"),
)


def output_id_problems(text: object) -> list[str]:
    """Why a text is not an output ID of the form of issue #38."""
    if not isinstance(text, str) or " " in text:
        return [f"{text!r} is not an output ID (<family>[<axis>=<value>]...)"]
    family = text.split("[", 1)[0]
    rest = text[len(family):]
    axes = AXIS.findall(rest)
    if not FAMILY.match(family) or "".join(f"[{a}={v}]" for a, v in axes) != rest:
        return [f"{text!r} is not an output ID (<family>[<axis>=<value>]...)"]
    named = [axis for axis, _ in axes]
    if any(axis not in AXES for axis in named) or named != sorted(set(named), key=AXES.index):
        return [f"{text!r}: the axes of a variant are {', '.join(AXES)}, each once, in "
                "this order"]
    return []


def planned(outputs: list[dict], records: list[dict]) -> list[dict]:
    """The outputs a person lists as planned: those of the kit whose table family gold
    includes, in the order of the kit, each by its output ID (issue #38). A generated
    kit has no variant key: the ID is the family."""
    included = {str(record.get("unit")) for record in records
                if record.get("id") == INCLUDE
                and (record.get("value") or {}).get("rule") == INCLUDED}
    return [{"id": str(output["unit"]), "unit": str(output["unit"])} for output in outputs
            if str(output.get("unit")) in included]


def answers(design: dict) -> dict[str, object]:
    """The answer to every question, from the design alone."""
    comparators = [arm["name"] for arm in designs.arms(design)
                   if designs.is_placebo(design, arm["name"])]
    populations = design["studyDesign"].get("analysisPopulations") or []
    return {
        "comparator": comparators[0] if len(comparators) == 1 else NONE,
        "analysis_sets": [str(population["name"]) for population in populations],
        "data_cut": str(design["study"].get("dataCutoffDate") or NONE),
    }


def outputs_file(outputs: list[dict], records: list[dict]) -> dict:
    return {"person": FORMAT, "outputs": planned(outputs, records)}


def start_file(design: dict) -> dict:
    given = answers(design)
    return {"person": FORMAT,
            "answers": [{"question": question.id, "text": question.text,
                         "answer": given[question.id]} for question in QUESTIONS]}


def text_of(name: str, data: dict) -> str:
    """A person input as it is written: the same data give the same bytes."""
    return HEADERS[name] + yaml.safe_dump(data, sort_keys=False, default_flow_style=False,
                                          allow_unicode=False, width=100)


def write(kit_dir: Path, design: dict, outputs: list[dict], records: list[dict]) -> None:
    """Write the two person inputs of a kit."""
    made = {"outputs": outputs_file(outputs, records), "start": start_file(design)}
    for name, data in made.items():
        path = kit_dir / FILES[name]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text_of(name, data), encoding="ascii", newline="\n")


def _answer_problems(question: Question, answer: object, design: dict | None) -> list[str]:
    """Why an answer has not the closed form of its question. With a design, an arm code
    is one of its arms and a set one of its populations."""
    where = f"{START}: {question.id}"
    if question.form == "arm":
        codes = None if design is None else [arm["name"] for arm in designs.arms(design)]
        if not isinstance(answer, str) or (answer != NONE and (
                not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", answer)
                or (codes is not None and answer not in codes))):
            return [f"{where}: {answer!r} is not the code of an arm"
                    + (f" of the design ({', '.join(codes)})" if codes is not None else "")
                    + f", nor '{NONE}'"]
    elif question.form == "sets":
        if not isinstance(answer, list) or any(name not in designs.POPULATIONS
                                               for name in answer):
            return [f"{where}: {answer!r} is not a list of names of analysis sets "
                    f"({', '.join(designs.POPULATIONS)})"]
    elif not isinstance(answer, str) or (answer != NONE and not DATE.match(answer)):
        return [f"{where}: {answer!r} is not a date (YYYY-MM-DD), nor '{NONE}'"]
    return []


def shape_problems(name: str, data: object, design: dict | None = None) -> list[str]:
    """Why a person input has not the closed form of its file: another key, another
    question, an answer that is not of the form of its question."""
    path = FILES[name]
    key = "outputs" if name == "outputs" else "answers"
    if not isinstance(data, dict) or set(data) != {"person", key}:
        return [f"{path}: holds {sorted(data) if isinstance(data, dict) else type(data).__name__}"
                f", not exactly `person` and `{key}`"]
    found = []
    if data["person"] != FORMAT:
        found.append(f"{path}: format {data['person']!r}, not {FORMAT}")
    items = data[key] if isinstance(data[key], list) else None
    if items is None or not all(isinstance(item, dict) for item in items):
        return [*found, f"{path}: `{key}` is not a list of items"]
    if name == "outputs":
        found += [f"{path}: the item {item!r} has not exactly an `id` and a `unit`, both text"
                  for item in items if set(item) != {"id", "unit"}
                  or not all(isinstance(value, str) for value in item.values())]
        if found:
            return found
        for item in items:
            found += [f"{path}: {problem}" for problem in output_id_problems(item["id"])]
            if not output_id_problems(item["id"]) and item["id"].split("[", 1)[0] != item["unit"]:
                found.append(f"{path}: the output {item['id']} is not of the family "
                             f"{item['unit']}")
        ids = [item["id"] for item in items]
        found += [f"{path}: the output ID {name} stands twice" for name in sorted(
            {name for name in ids if ids.count(name) > 1})]
        return found
    asked = [item.get("question") for item in items]
    if asked != [question.id for question in QUESTIONS]:
        found.append(f"{path}: the questions are {asked}, not the fixed list "
                     f"{[question.id for question in QUESTIONS]}")
        return found
    for question, item in zip(QUESTIONS, items, strict=True):
        if set(item) != {"question", "text", "answer"}:
            found.append(f"{path}: {question.id}: the item holds {sorted(item)}, not exactly "
                         "`question`, `text` and `answer`")
        elif item["text"] != question.text:
            found.append(f"{path}: {question.id}: the text is not the text of the question")
        else:
            found += _answer_problems(question, item["answer"], design)
    return found


def read(kit_dir: Path, name: str) -> object:
    with open(kit_dir / FILES[name], encoding="ascii") as handle:
        return yaml.safe_load(handle)


def problems(kit_dir: Path, design: dict, outputs: list[dict], records: list[dict]) -> list[str]:
    """Why the person inputs of a generated kit are not those the rule gives (the check of
    the generator). A value that the design does not state is a derived value: it is
    named, with what the design states."""
    found = []
    folder = kit_dir / FOLDER
    held = sorted(path.relative_to(kit_dir).as_posix() for path in folder.rglob("*")
                  if path.is_file()) if folder.is_dir() else []
    found += [f"{path}: not a person input ({', '.join(sorted(FILES.values()))})"
              for path in held if path not in FILES.values()]
    wanted = {"outputs": outputs_file(outputs, records), "start": start_file(design)}
    for name, path in FILES.items():
        if path not in held:
            found.append(f"{path}: missing")
            continue
        try:
            data = read(kit_dir, name)
        except (yaml.YAMLError, UnicodeDecodeError) as error:
            found.append(f"{path}: not readable ({error})")
            continue
        shape = shape_problems(name, data, design)
        found += shape
        if shape:
            continue
        if name == "start":
            stated = answers(design)
            for item in data["answers"]:
                if item["answer"] != stated[item["question"]]:
                    found.append(f"{path}: {item['question']}: {item['answer']!r} is a derived "
                                 f"value: the design states {stated[item['question']]!r}, and "
                                 "an answer holds only what the design states")
        elif data != wanted[name]:
            found.append(f"{path}: the outputs are {data['outputs']}; gold plans "
                         f"{wanted[name]['outputs']}")
        text = (kit_dir / path).read_text(encoding="ascii")
        if not found and text != text_of(name, wanted[name]):
            found.append(f"{path}: not the bytes the generator writes")
    return found
