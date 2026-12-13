"""Population flags by meaning (ADR-030, decision 6; issue #42, item 6).

At stage T the reader works on delivered ADaM (ADR-016). The task text tells it to match
an analysis set to its flag by the flag's label first, then by the plan's definition of
the set, never by the variable's name alone. A task of stage C builds its own ADaM and
has no such paragraph; no score changes.
"""

from __future__ import annotations

from specfirst.compile import catalog as catalogs
from specfirst.harness import task as tasks
from specfirst.paths import repo_root

UNITS = ("tfl-ae-summary",)
RULE = ("Match an analysis set to its flag by the flag's label first, where the data has "
        "one (the column's label in the Parquet file's field metadata), then by the plan's "
        "definition of the set, never by the variable's name alone.")


def text(stage: str, real: bool = False) -> str:
    catalog = catalogs.load(catalogs.default_dir(repo_root()))
    keys = tasks.keys_of(catalog, UNITS)
    made = (tasks.render_real(catalog, UNITS, keys, ("sap",), []) if real
            else tasks.render(catalog, UNITS, keys, stage, []))
    return " ".join(made.split())


def test_a_task_of_stage_t_matches_a_population_flag_by_its_meaning():
    assert RULE in text("T")
    assert "a population flag of ADSL" in text("T")


def test_the_real_study_s_task_says_so_too():
    assert RULE in text("T", real=True)


def test_a_task_of_stage_c_builds_its_adam_and_has_no_such_paragraph():
    assert RULE not in text("C")
