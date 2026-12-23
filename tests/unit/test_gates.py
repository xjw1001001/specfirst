"""The gate runner: it passes only when every check passes, and never by skipping."""

from __future__ import annotations

import subprocess
import sys
import textwrap

import pytest

from specfirst import gates
from specfirst.gates import Check, junit_problems, run_gate


def gate(root, checks):
    lines: list[str] = []
    code = run_gate(root, "demo", tuple(checks), echo=lines.append)
    return code, "\n".join(lines)


def passing(ctx):
    ctx.out("all good")
    return True


def failing(ctx):
    ctx.out("something is wrong")
    return False


def crashing(ctx):
    raise RuntimeError("boom")


def test_gate_passes_when_every_check_passes(repo):
    code, text = gate(repo, [Check("one", "cmd one", passing), Check("two", "cmd two", passing)])
    assert code == 0
    assert "== [1/2] one: cmd one" in text
    assert text.endswith("GATE demo: PASS")
    log = (repo / "build" / "gates" / "demo" / "gate.log").read_text(encoding="utf-8")
    assert log.rstrip("\n") == text


def test_one_failing_check_fails_the_gate_and_the_rest_still_run(repo):
    code, text = gate(repo, [Check("one", "cmd", failing), Check("two", "cmd", passing)])
    assert code == 1
    assert "-- FAIL one" in text and "-- PASS two" in text
    assert text.endswith("GATE demo: FAIL")


def test_crashing_check_is_a_failing_check(repo):
    code, text = gate(repo, [Check("one", "cmd", crashing)])
    assert code == 1 and "RuntimeError: boom" in text


def test_gate_names_the_commit(repo, git):
    code, text = gate(repo, [Check("one", "cmd", passing)])
    assert git(repo, "rev-parse", "HEAD") in text.splitlines()[0]


def test_clean_flag_fails_on_uncommitted_changes(repo):
    checks = (Check("one", "cmd", passing),)
    lines: list[str] = []
    assert run_gate(repo, "demo", checks, echo=lines.append, require_clean=True) == 0
    assert "(clean)" in lines[0]

    (repo / "README.md").write_bytes(b"edited after the commit\n")
    lines = []
    assert run_gate(repo, "demo", checks, echo=lines.append, require_clean=True) == 1
    assert "(with uncommitted changes)" in lines[0]
    assert lines[-1] == "GATE demo: FAIL"
    assert not any(line.startswith("== ") for line in lines)  # no check ran

    lines = []
    assert run_gate(repo, "demo", checks, echo=lines.append) == 0  # no flag: it only says so
    assert "(with uncommitted changes)" in lines[0]


def test_unknown_work_package(repo):
    lines: list[str] = []
    assert run_gate(repo, "no-such-wp", echo=lines.append) == 2
    assert "no gate is defined" in lines[0]


def test_base0_gate_has_the_checks_of_the_plan():
    names = [check.name for check in gates.GATES["base-0"]]
    for needed in ("environment", "pins", "evidence tests", "R packages", "ASCII"):
        assert needed in names
    assert names[0] == "environment"  # drift is checked first (rule R3)


def test_repo1_gate_has_the_checks_of_its_issues():
    names = [check.name for check in gates.GATES["repo-1"]]
    assert names[0] == "environment" and names[-1] == "ASCII"
    for needed in ("unit tests", "lessons", "issue forms and owners", "sources in CI",
                   "study data in git", "engine manifest", "engines fetch", "release"):
        assert needed in names


def test_issue32_gate_has_the_checks_of_its_issue():
    names = [check.name for check in gates.GATES["issue-32"]]
    assert names[0] == "environment" and names[-1] == "ASCII"
    for needed in ("registry", "engine manifest", "unit tests", "method vectors", "survival",
                   "cache untouched"):
        assert needed in names
    assert set(gates.SURVIVAL_TESTS) == {"S1-engines", "S2-curves", "S3-ties", "S4-recompute",
                                         "S5-planted"}
    assert "survival" in gates.ISSUE32_METHOD_TESTS
    assert "model-vectors" in gates.ISSUE32_METHOD_TESTS


def test_real1_gate_has_the_checks_of_the_plan():
    names = [check.name for check in gates.GATES["real-1"]]
    assert names[0] == "environment"
    for needed in ("pins", "unit tests", "kit", "P1 determinism", "P2 reproduction", "trace",
                   "pilot tests", "ASCII"):
        assert needed in names
    # P2 and the trace check the first of the two builds that P1 made.
    assert names.index("P1 determinism") < names.index("P2 reproduction") < names.index("trace")
    # The cache is verified before it is used and again after everything that reads it.
    assert names.index("pins") < names.index("kit") < names.index("pilot tests")
    assert names.index("pilot tests") < names.index("cache untouched")
    assert gates.PILOT_P2 == "TOTAL cells=9119605 mismatched=0"  # E1


def test_real2_gate_has_the_checks_of_the_plan(root, tmp_path):
    """PLAN.md section 13.3: both engines, their agreement, P1, planted defects."""
    names = [check.name for check in gates.GATES["real-2"]]
    assert names[0] == "environment"
    # Everything the gate of real-1 checks is checked again.
    assert set(names) >= {check.name for check in gates.GATES["real-1"]}
    for needed in ("registry", "method vectors", "results", "planted defects"):
        assert needed in names
    # The results are those of the first of the two builds that P1 made.
    assert names.index("P1 determinism") < names.index("results") < names.index("planted defects")
    assert names.index("planted defects") < names.index("cache untouched")
    assert (gates.PILOT_EMBEDDED, gates.PILOT_REPRODUCED) == (3735, 3711)  # E2
    assert set(gates.REAL2_DEFECTS) == {"D1-arms", "D2-set", "D3-quantile", "D4-subset",
                                        "D5-engines"}

    # The results check fails when an engine is missing or reproduces too few.
    from specfirst.machine import build

    def counts(python, r=None):
        found = [{"set": gates.PILOT_EXAMPLE, "engine": "Python", "total": 3735,
                  "reproduced": python, "not_reproduced": 3735 - python, "explained": True}]
        if r is not None:
            found.append({**found[0], "engine": "R", "reproduced": r})
        # Another result set of the kit (real-5a: our own event, nothing embedded) is
        # judged by result_checks, not counted against E2.
        found.append({**found[0], "set": "efficacy-adas", "total": 0, "reproduced": 0})
        return found

    said: list[str] = []
    ctx = gates.Context(tmp_path, "demo", said.append)
    try:
        for given, expected in ((counts(3711, 3711), True), (counts(3711), False),
                                (counts(3711, 3710), False), (counts(3735, 3735), True)):
            build_checks = build.result_checks
            build.result_checks = lambda *args, given=given, **kwargs: (True, given)
            try:
                assert gates._results(ctx) is expected, given
            finally:
                build.result_checks = build_checks
    finally:
        ctx.close()
    assert any("expected the engines Python and R, found ['Python']" in line for line in said)
    assert any("the R engine reproduces 3710 of 3735" in line for line in said)


def test_real3a_gate_has_the_checks_of_adr_005(root, tmp_path, monkeypatch):
    """ADR-005, part real-3a: the gate of real-2, the grid text, the trace of the cells, P1."""
    checks = gates.GATES["real-3a"]
    names = [check.name for check in checks]
    assert names[0] == "environment"
    # Everything the gate of real-2 checks is checked again, by the same functions.
    before = {check.name: check.run for check in gates.GATES["real-2"]}
    after = {check.name: check.run for check in checks}
    assert set(after) == {*before, "grids"}
    assert all(after[name] is run for name, run in before.items() if name != "planted defects")
    assert names.index("P1 determinism") < names.index("trace") < names.index("grids")
    assert names.index("grids") < names.index("planted defects") < names.index("cache untouched")
    # catalog-4d2: D18-unconfirmed, the pilot's unconfirmed decisions held to a pinned list.
    assert set(gates.REAL3A_DEFECTS) == {*gates.REAL2_DEFECTS, "D6-proofs", "D7-display",
                                         "D8-trace", "D18-unconfirmed"}
    # Issue #31 adds the demographics and the table by organ class and term; real-3 the
    # vital signs.
    assert gates.PILOT_GRIDS == {"Out14-1-1": (104, 147, 0), "Out14-3-1-1": (27, 51, 0),
                                 "Out14-3-2-1": (1275, 1940, 408),
                                 "Out14-3-3-1a": (1590, 2019, 0),
                                 "Out14-3-3-1b": (1515, 2019, 0)}

    # The check of the grids fails on anything but: the outputs the gate names, their
    # cells and results, the results without a formatted value it expects, and every other
    # cell equal or with one classified difference.
    from specfirst.machine import build

    def count(output="Out14-3-1-1", **changed):
        cells, results, unformatted = gates.PILOT_GRIDS.get(output, (27, 51, 0))
        return {"set": gates.PILOT_EXAMPLE, "output": output, "cells": cells,
                "results": results, "equal": cells - unformatted, "differing": 0,
                "classified": 0, "no_reference": unformatted, "uncompared": unformatted,
                "problems": 0, **changed}

    def three(**summary):
        return [count("Out14-1-1"), count(**summary), count("Out14-3-2-1"),
                count("Out14-3-3-1a"), count("Out14-3-3-1b")]

    said: list[str] = []
    ctx = gates.Context(tmp_path, "demo", said.append)
    try:
        for given, passes, expected in (
            (three(), True, True),
            (three(equal=25, differing=2, classified=2), True, True),
            (three(), False, False),  # the check of the build itself failed
            (three(equal=26, differing=1), True, False),  # a difference with no class
            (three(cells=24, results=48, equal=24), True, False),  # a row is missing
            (three(equal=26, no_reference=1, uncompared=1), True, False),  # not formatted
            ([], True, False),
            ([*three(), count("Out14-9-9")], True, False),  # an output it does not know
            ([count("Out14-1-1"), count()], True, False),  # an output it asks for is missing
            ([*three(), count(set="efficacy-adas", output="Out14-3-01")], True, True),  # 5a
        ):
            monkeypatch.setattr(build, "display_checks",
                                lambda *args, g=given, p=passes, **kwargs: (p, g))
            assert gates._grids(ctx) is expected, given
    finally:
        ctx.close()
    assert any("The gate asks for 27 cells that show 51 results" in line for line in said)
    assert any("the kit builds [], the gate asks for ['Out14-1-1', 'Out14-3-1-1', "
               "'Out14-3-2-1', 'Out14-3-3-1a', 'Out14-3-3-1b']" in line for line in said)
    assert "fisher-limit" in gates.REAL2_METHOD_TESTS  # the review of real-3a, F9


def test_real3_gate_has_the_checks_of_plan_13_3(tmp_path, monkeypatch):
    """PLAN.md 13.3, real-3: the five grids, every numeric cell traced, P1, the viewer."""
    checks = gates.GATES["real-3"]
    names = [check.name for check in checks]
    assert names[0] == "environment" and names[-1] == "ASCII"
    before = {check.name: check.run for check in gates.GATES["real-3a"]}
    after = {check.name: check.run for check in checks}
    assert set(after) == {*before, "trace of the grids", "recompute", "review",
                          "decisions"} - {"trace"}
    assert all(after[name] is run for name, run in before.items()
               if name not in ("trace", "planted defects"))
    assert after["recompute"] is gates._recompute  # the page reads the recomputation
    assert names.index("P1 determinism") < names.index("trace of the grids") < names.index(
        "grids") < names.index("recompute") < names.index("review") < names.index(
        "planted defects")
    assert set(gates.REAL3_DEFECTS) == {*gates.REAL3A_DEFECTS, "D13-review", "D14-vital-signs"}
    assert gates.REAL3_REVIEW_OUTPUTS == tuple(gates.PILOT_GRIDS)

    # The trace of the grids fails unless every one of the five is walked, with its cells,
    # and every cell with results is complete.
    from specfirst.machine import build

    def line(output, cells, numeric, complete, with_results):
        return (f"grid {output}: {cells} cells, {numeric} print a number; {complete} of the "
                f"{with_results} cells with results have a complete path to SDTM columns")

    def lines(**changed):
        found = {output: (cells, cells, cells, cells)
                 for output, (cells, _, _) in gates.PILOT_GRIDS.items()}
        found.update(changed)
        return [line(output, *counts) for output, counts in found.items()]

    said: list[str] = []
    ctx = gates.Context(tmp_path, "demo", said.append)
    try:
        for given, passes, expected in (
            (lines(), True, True),
            (lines(), False, False),
            (lines(**{"Out14-3-3-1a": (1590, 1263, 1262, 1263)}), True, False),
            (lines(**{"Out14-3-3-1b": (1515, 0, 0, 0)}), True, False),
            (lines(**{"Out14-1-1": (100, 100, 100, 100)}), True, False),
            (lines()[:4], True, False),
        ):
            monkeypatch.setattr(build, "trace", lambda root, kit, folder, out, g=given, p=passes:
                                [out(text) for text in g] and p)
            assert gates._trace_grids(ctx) is expected, given
    finally:
        ctx.close()
    assert any("Out14-3-3-1b was not walked" in text for text in said)


def test_real5a_gate_has_the_checks_of_adr_012(tmp_path, monkeypatch):
    """ADR-012, part real-5a: the gate of real-3a, the CSR tables, the decisions."""
    checks = gates.GATES["real-5a"]
    names = [check.name for check in checks]
    assert names[0] == "environment"
    before = {check.name: check.run for check in gates.GATES["real-3a"]}
    after = {check.name: check.run for check in checks}
    assert set(after) == {*before, "efficacy", "decisions"}
    changed = {"method vectors", "planted defects"}  # with the tests of real-5a required
    assert all(after[name] is run for name, run in before.items() if name not in changed)
    assert names.index("P1 determinism") < names.index("trace") < names.index("efficacy")
    assert names.index("efficacy") < names.index("planted defects") < names.index(
        "cache untouched")
    assert set(gates.REAL5A_DEFECTS) == {*gates.REAL3A_DEFECTS, "D9-efficacy",
                                         "D10-trace-model"}
    assert "model-vectors" in gates.REAL5A_METHOD_TESTS
    assert set(gates.EFFICACY_GRIDS) == {"Out14-3-01", "Out14-3-03", "Out14-3-05"}

    from specfirst.machine import build

    def count(output: str, **changed) -> dict:
        return {"set": gates.EFFICACY_SET, "output": output, "reference": "csr",
                "cells": 51, "printed": 40, "equal": 48, "differing": 3, "classified": 3,
                "classes": {"rule_choice": 3}, "problems": 0, **changed}

    every = [count(name) for name in sorted(gates.EFFICACY_GRIDS)]
    said: list[str] = []
    ctx = gates.Context(tmp_path, "demo", said.append)
    try:
        for given, passes, expected in (
            (every, True, True),
            (every, False, False),  # the check of the build itself failed
            ([*every[:2], count("Out14-3-05", classified=2)], True, False),  # one with no class
            ([*every[:2], count("Out14-3-05", problems=1)], True, False),
            ([*every[:2], count("Out14-3-05", cells=48, equal=45)], True, False),  # a row less
            ([*every[:2], count("Out14-3-05", printed=39)], True, False),
            ([*every[:2], count("Out14-3-05", reference="ars")], True, False),
            (every[:2], True, False),  # a table missing
            # A table of another part (real-5b) is judged by display_checks and counted by
            # the gate of its part, not by this one.
            ([*every, count("Out14-3-11")], True, True),
        ):
            monkeypatch.setattr(build, "display_checks",
                                lambda *args, g=given, p=passes, **kwargs: (p, g))
            assert gates._efficacy(ctx) is expected, given
    finally:
        ctx.close()
    assert any("classified differences: 9 rule_choice" in line for line in said)
    assert any("The gate asks for 51 cells against CSR Table 14-3.05" in line for line in said)


def test_real5b_gate_has_the_checks_of_adr_012(tmp_path, monkeypatch):
    """ADR-012, part real-5b: the gate of real-5a for its two tables, E22 and CMH."""
    names = [check.name for check in gates.GATES["real-5b"]]
    before = {check.name: check.run for check in gates.GATES["real-5a"]}
    after = {check.name: check.run for check in gates.GATES["real-5b"]}
    assert set(after) == {*before, "E22 hint", "CMH"} - {"grids"}
    changed = {"efficacy", "planted defects"}
    assert all(after[name] is run for name, run in before.items()
               if name not in changed and name in after)
    assert names.index("efficacy") < names.index("E22 hint") < names.index("planted defects")
    assert set(gates.REAL5B_DEFECTS) == {*gates.REAL5A_DEFECTS, "D11-efficacy-5b",
                                         "D12-cmh-engines"}
    assert set(gates.REAL5B_GRIDS) == {"Out14-3-11", "Out14-3-13"}
    assert gates.REAL5B_GRIDS["Out14-3-13"][0] == "efficacy-cibic"

    from specfirst.machine import build

    said: list[str] = []
    ctx = gates.Context(tmp_path, "demo", said.append)
    # The E22 hint: of the 24 cells of 14-3.11, 9 are empty and 3 are the header's counts;
    # the 12 others differ at Week 24, each with a proof from the averaged analyses.
    table = {"set": gates.EFFICACY_SET, "output": "Out14-3-11", "reference": "csr",
             "cells": 24, "printed": 15, "equal": 12, "differing": 12, "classified": 12,
             "classes": {"rule_choice": 12}, "problems": 0}
    averaged = [{"cell": f"cell:Out14-3-11/r{n}/c3", "proof": {
        "kind": "other_build", "analyses": {"An_X": "An_X_Avg"}}} for n in range(12)]
    monkeypatch.setattr("specfirst.machine.csr.load_exceptions",
                        lambda path, a=averaged: {"Out14-3-11": a})
    try:
        for given, entries, expected in (
            (table, averaged, True),
            (dict(table, equal=13, differing=11, classified=11), averaged[:11], False),
            (table, averaged[:11], False),
            (table, [dict(e, proof={"kind": "other_pattern"}) for e in averaged], False),
        ):
            monkeypatch.setattr(build, "display_checks",
                                lambda *args, g=given, **kwargs: (True, [g]))
            monkeypatch.setattr("specfirst.machine.csr.load_exceptions",
                                lambda path, a=entries: {"Out14-3-11": a})
            assert gates._e22_hint(ctx) is expected, (given, len(entries))
    finally:
        ctx.close()
    assert any("the hint holds" in line for line in said)


def test_the_cmh_check_of_real5b_sees_a_disagreement(tmp_path):
    """The gate check `CMH` (rule R11) on ARD files of its own, with planted defects
    (review of real-5b, F2): a value moved, a row left out, a missing value."""
    import json

    folder = tmp_path / "build" / "p1" / gates.PILOT / "first" / "gold" / "ard"
    folder.mkdir(parents=True)

    def row(week: str, value) -> dict:
        return {"id": f"ard:An_CIBIC_{week}_Cmh/Mth_Cmh_1_pval/*", "method_id": "test.cmh",
                "raw_value": value}

    python = [row("W08", 0.2727284040371243), row("W16", 0.40031471449145817),
              row("W24", 0.6180439310104722),
              {"id": "ard:An_CIBIC_W08_N/Mth_Count_1_n/Grp_Pbo", "method_id": "count.subjects",
               "raw_value": 77}]

    def check(r_rows: list[dict]) -> bool:
        for name, rows in (("efficacy-cibic.jsonl", python), ("efficacy-cibic.r.jsonl", r_rows)):
            (folder / name).write_text("".join(json.dumps(r) + "\n" for r in rows),
                                       encoding="ascii")
        ctx = gates.Context(tmp_path, "demo", lambda line: None)
        try:
            return gates._cmh_engines(ctx)
        finally:
            ctx.close()

    assert check(python) is True
    assert check([dict(r, raw_value=r["raw_value"] * (1 + 5e-10)) for r in python]) is True
    assert check([dict(r, raw_value=r["raw_value"] * (1 + 2e-9)) if "W16" in r["id"] else r
                  for r in python]) is False
    assert check([r for r in python if "W24" not in r["id"]]) is False
    assert check([dict(r, raw_value=None) if "W08" in r["id"] else r for r in python]) is False


def test_real5_gate_holds_the_14_model_based_tables():
    """PLAN.md 13.3, real-5 (D2): the checks of the gate of real-5b for all 14 tables, with
    the tests of the tables of real-5; with real-4's 16 they are the 30 CSR tables."""
    before = {check.name: check.run for check in gates.GATES["real-5b"]}
    after = {check.name: check.run for check in gates.GATES["real-5"]}
    changed = {"efficacy": "tables", "CMH": "CMH", "planted defects": "planted defects"}
    assert set(after) == {changed.get(name, name) for name in before} | {"table tests"}
    assert all(after[name] is run for name, run in before.items() if name not in changed)
    # Three planted defects read every table of the kit with a CSR page or a record: the
    # page's completeness, the sign-offs, the unconfirmed decisions; D15 the texts.
    assert set(gates.REAL5_DEFECTS) == {*gates.REAL5B_DEFECTS, "D15-texts", "D16-completeness",
                                        "D17-references", "D18-unconfirmed"}
    assert after["CMH"] is not before["CMH"]
    names = list(after)
    assert names[0] == "environment" and names.index("P1 determinism") < names.index("tables")
    tables = [table for _, table, _, _ in gates.REAL5_GRIDS.values()]
    assert len(tables) == len(set(tables)) == 14
    assert not set(tables) & set(gates.REAL4_TABLES)
    assert len({*tables, *gates.REAL4_TABLES}) == 30
    assert {**gates.EFFICACY_GRIDS, **gates.REAL5B_GRIDS}.items() <= gates.REAL5_GRIDS.items()
    assert all(output == f"Out{table.replace('.', '-')}"
               for output, (_, table, _, _) in gates.REAL5_GRIDS.items())


def test_real5_gate_asks_for_tests_that_exist(root):
    """A name the gate requires and no test has would stop it hours later; so would a test
    that lost its plant."""
    run = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q",
                          *gates.REAL5_TESTS], cwd=root, capture_output=True, text=True,
                         check=True)
    names = run.stdout.splitlines()
    assert {"tests/unit/test_real5_5c.py", "tests/unit/test_real5_5d.py",
            "tests/unit/test_csr_other_records.py"} <= set(gates.REAL5_TESTS)
    for path, required in gates.REAL5_TESTS.items():
        held = [name.partition("::")[2] for name in names if name.startswith(path)]
        assert [test_id for test_id in required
                if not any(gates._ran(test_id, name) for name in held)] == []
    # The test that holds the cells of each table, by its whole name: other tests have the
    # table's ID as their parameter too (the review of real-5, H2).
    asked = {test_id for required in gates.REAL5_TESTS.values() for test_id in required}
    tables = [output for output, (name, *_) in gates.REAL5_GRIDS.items()
              if name in ("csr-real-5c", "csr-real-5d")]
    assert len(tables) == 9
    assert {f"test_every_cell_equals_the_csr_or_has_its_entry[{output}]"
            for output in tables} <= asked


def test_a_gate_asks_for_a_test_by_its_name_or_by_its_parameters(tmp_path):
    report = tmp_path / "report.xml"
    report.write_text('<testsuites><testsuite><testcase name="test_one"/>'
                      '<testcase name="test_two[a plant]"/></testsuite></testsuites>',
                      encoding="ascii")
    assert junit_problems(report, ("test_one", "test_two", "a plant", "test_two[a plant]")) == []
    # A part of a name is no name (the review of real-5, G4), and the parameters of one test
    # do not stand for those of another (H2).
    for gone in ("test_three", "test_on", "plant", "one", "test_one[a plant]"):
        assert junit_problems(report, (gone,)) == [f"required test [{gone}] did not run"]


def test_real5_gate_pins_the_differences_of_each_table_by_proof(tmp_path, monkeypatch):
    """The review of real-5, F2: gold on the CSR's rule and no entry left would have the
    cells and the printed cells the gate asks for, all equal. So the gate asks for the
    number of classified cells by proof, and of classified texts, of each table."""
    from specfirst.machine import build

    assert set(gates.REAL5_DIFFERENCES) == set(gates.REAL5_GRIDS)
    assert sum(sum(proofs.values()) for proofs, _ in gates.REAL5_DIFFERENCES.values()) == 82
    assert sum(texts for _, texts in gates.REAL5_DIFFERENCES.values()) == 4

    def counts(output: str = "", **changed) -> list[dict]:
        made = []
        for name, (event_set, _, cells, printed) in gates.REAL5_GRIDS.items():
            proofs, texts = gates.REAL5_DIFFERENCES[name]
            held = sum(proofs.values())
            row = {"set": event_set, "output": name, "reference": "csr", "cells": cells,
                   "printed": printed, "equal": cells - held, "differing": held,
                   "classified": held, "classes": {"rule_choice": held} if held else {},
                   "proofs": dict(proofs), "texts": {"classified": texts}, "problems": 0}
            made.append({**row, **changed} if name == output else row)
        return made

    ctx = gates.Context(tmp_path, "demo", lambda line: None)
    none = {"differing": 0, "classified": 0, "classes": {}, "proofs": {}}
    try:
        for given, expected in (
            (counts(), True),
            (counts("Out14-6-05", equal=714, **none), False),  # gold took the CSR's rule
            (counts("Out14-6-06", equal=49, **none), False),
            (counts("Out14-6-05", proofs={"other_build": 3}), False),  # by another proof
            (counts("Out14-3-07", texts={"classified": 1}), False),
            (counts("Out14-6-05", texts={"classified": 1}), False),
        ):
            monkeypatch.setattr(build, "display_checks",
                                lambda *args, g=given, **kwargs: (True, g))
            assert gates._model_grids(ctx) is expected
    finally:
        ctx.close()


def test_real5_gate_asks_that_the_sign_offs_hold(tmp_path, monkeypatch):
    from specfirst.machine import references

    ctx = gates.Context(tmp_path, "demo", lambda line: None)
    try:
        for tables, signed, expected in ((True, True, True), (False, True, False),
                                         (True, False, False)):
            monkeypatch.setattr(gates, "_model_grids", lambda ctx, t=tables: t)
            monkeypatch.setattr(references, "checks", lambda *args, s=signed: s)
            assert gates._model_based(ctx) is expected
    finally:
        ctx.close()


def test_real5_cmh_check_counts_the_tests_with_a_value_and_without(tmp_path, monkeypatch):
    """Rule R11 on the three CMH tables: a parameter with one category has no p-value, in
    neither engine; a value in one engine alone fails, and so does another count."""
    import json

    folder = tmp_path / "first" / "gold" / "ard"
    folder.mkdir(parents=True)
    monkeypatch.setattr(gates, "_first_build", lambda ctx: tmp_path / "first")
    values = {"a": 0.25, "b": 0.5, "c": None}
    rows = [{"id": key, "method_id": "test.cmh", "raw_value": value}
            for key, value in values.items()]
    said: list[str] = []

    def check(other: list[dict], asked: tuple[int, int] = (3, 2)) -> bool:
        for suffix, given in (("", rows), (".r", other)):
            (folder / f"demo{suffix}.jsonl").write_text(
                "".join(json.dumps(row) + "\n" for row in given), encoding="ascii")
        ctx = gates.Context(tmp_path, "demo", said.append)
        try:
            return gates._cmh_engines_of({"demo": asked})(ctx)
        finally:
            ctx.close()

    assert check(rows) is True
    assert any("3 results in both engines, 1 of them without a value in either" in line
               for line in said)
    assert check([dict(row, raw_value=0.1) if row["id"] == "c" else row for row in rows]) is False
    assert check([dict(row, raw_value=None) if row["id"] == "a" else row
                  for row in rows]) is False
    assert check(rows[:2]) is False
    assert check(rows, (3, 3)) is False
    assert check(rows, (2, 2)) is False
    assert sum(number for number, _ in gates.REAL5_CMH.values()) == 3 + 52


def test_std1_gate_has_the_checks_of_the_plan():
    """PLAN.md section 13.4: round trip, yamaa check, ARS schema, public sources."""
    names = [check.name for check in gates.GATES["std-1"]]
    for needed in ("round trip", "yamaa check", "ARS schema", "public sources",
                   "catalog", "house standard", "unit tests", "ASCII"):
        assert needed in names
    assert names[0] == "environment"  # drift is checked first (rule R3)
    assert names.index("pins") < names.index("public sources")  # the cache is verified first


def test_catalog4a_gate_has_the_checks_of_the_standard_on_version_4():
    """ADR-029: the gate of version 4 runs the checks of std-2c1 on its pair, but for the
    grids of the slice, which stays on version 3 until part catalog-4d moves it."""
    names = [check.name for check in gates.GATES["catalog-4a"]]
    before = [check.name for check in gates.GATES["std-2c1"]]
    assert names == [name for name in before if name != "layout v0"]
    commands = {check.name: check.shows for check in gates.GATES["catalog-4a"]}
    for name in ("catalog", "public sources", "round trip", "yamaa check", "yamaa run",
                 "ARS schema", "house standard"):
        assert commands[name].endswith("--catalog catalog@4 --house open-default@4")
    assert commands["migration"].endswith("catalog@3 to catalog@4")
    assert "open-default@4" in commands["defaults"] and "catalog@4" in commands["templates"]


def test_catalog4b_gate_adds_the_review_list():
    """ADR-030, decision 3: the gate of catalog-4b is that of catalog-4a with the check
    "review list", which reads docs/state/sme-review.md and never writes it."""
    names = [check.name for check in gates.GATES["catalog-4b"]]
    before = [check.name for check in gates.GATES["catalog-4a"]]
    assert [name for name in names if name != "review list"] == before
    assert names.index("review list") == names.index("templates") + 1
    commands = {check.name: check.shows for check in gates.GATES["catalog-4b"]}
    assert commands["review list"] == "specfirst status --review"


def test_catalog4c_gate_adds_the_stated_design():
    """ADR-030, decision 5: the gate of catalog-4c is that of catalog-4b with the check
    "stated design" on the pilot, before the cache is checked again."""
    names = [check.name for check in gates.GATES["catalog-4c"]]
    before = [check.name for check in gates.GATES["catalog-4b"]]
    assert [name for name in names if name != "stated design"] == before
    assert names.index("stated design") == names.index("review list") + 1
    commands = {check.name: check.shows for check in gates.GATES["catalog-4c"]}
    assert commands["stated design"] == "specfirst.kitdesign.run: cdiscpilot01"


def test_catalog5a_gate_has_the_checks_of_the_standard_on_version_5():
    """ADR-051, decision 3: the gate of version 5 is that of catalog-4b on its pair, with the
    migration from version 4 and the tables of a planned arm without subjects (decision 3c)."""
    names = [check.name for check in gates.GATES["catalog-5a"]]
    before = [check.name for check in gates.GATES["catalog-4b"]]
    assert [name for name in names if name != "columns without subjects"] == before
    assert names.index("columns without subjects") == names.index("review list") + 1
    commands = {check.name: check.shows for check in gates.GATES["catalog-5a"]}
    for name in ("catalog", "public sources", "round trip", "yamaa check", "yamaa run",
                 "ARS schema", "house standard"):
        assert commands[name].endswith("--catalog catalog@5 --house open-default@5")
    assert commands["migration"].endswith("catalog@4 to catalog@5")
    assert "open-default@5" in commands["defaults"]
    assert commands["templates"].endswith("catalog@5, open-default@5")
    assert commands["columns without subjects"].startswith("specfirst.gen.emptyarms.check")


@pytest.mark.parametrize("gate, pair", [("catalog-4a", 4), ("catalog-4b", 4), ("catalog-4c", 4),
                                        ("catalog-5a", 5)])
def test_a_gate_of_a_version_runs_its_checks_on_the_pair_it_shows(monkeypatch, gate, pair):
    """What a check shows and what it runs are two texts: planted, a check of catalog-5a that
    runs on version 4 while it shows version 5."""
    from specfirst.compile import gate as std1

    ran = {}

    def record(name):
        def check(root, out, *args):
            ran[name] = args
            return True
        return check

    for name in ("catalog_check", "sources_check", "roundtrip_check", "yamaa_check",
                 "run_check", "tables_check", "house_check", "migration_check",
                 "defaults_check", "templates_check"):
        monkeypatch.setattr(std1, name, record(name))
    made = (gates._catalog5() if pair == 5 else gates._catalog4(
        review=gate != "catalog-4a", design=gate == "catalog-4c"))
    context = type("Context", (), {"root": None, "out": print})()
    wanted = (f"catalog@{pair}", f"open-default@{pair}")
    for check in made:
        if check.name in ("catalog", "public sources", "round trip", "yamaa check", "yamaa run",
                          "ARS schema", "house standard", "migration", "defaults", "templates"):
            assert check.run(context) is True
    assert len(ran) == 10
    assert {args[0] for args in ran.values()} == {wanted}
    assert ran["migration_check"] == (wanted, f"catalog@{pair - 1}")


def test_std2a_gate_has_the_checks_of_adr_025():
    """PLAN.md section 13.4 and ADR-025: the check by result on the pilot, the records against
    the build, and the planted defects of the check."""
    names = [check.name for check in gates.GATES["std-2a"]]
    for needed in ("by result", "build", "decisions", "planted defects", "unit tests",
                   "cache untouched", "ASCII"):
        assert needed in names
    assert names[0] == "environment"
    assert names.index("build") < names.index("decisions")
    assert gates.BYRESULT_DEFECTS == ("B1-value", "B2-catalog-gap", "B3-untaken", "B4-hiding",
                                      "B5-missing", "B6-inert", "B7-outside", "B8-end-to-end",
                                      "B9-held", "B10-rows")


def test_std2b_gate_has_the_checks_of_adr_026():
    """PLAN.md section 13.4 and ADR-026: the scripted edits rebuilt and held to full builds,
    P1 of the diff, and the planted defects of the prediction."""
    names = [check.name for check in gates.GATES["std-2b"]]
    for needed in ("rebuild", "P1 of the diff", "planted defects", "unit tests",
                   "cache untouched", "ASCII"):
        assert needed in names
    assert names[0] == "environment"
    assert names.index("rebuild") < names.index("P1 of the diff")
    assert gates.REBUILD_STUDIES == ("cdiscpilot01", "sep01")
    assert gates.REBUILD_DEFECTS == ("C1-edits", "C2-own-value", "C3-kit", "R1-skip",
                                     "R2-edge", "R3-stale", "R4-cell", "R5-element",
                                     "R6-output")


def test_the_rebuild_checks_of_the_gate_fail(tmp_path, monkeypatch):
    """std-2b (ADR-026): the check fails when one study fails; P1 fails on a diff that
    differs from the one written, or that was not written."""
    from specfirst.edit import rebuild

    said: list[str] = []
    ctx = gates.Context(tmp_path, "demo", said.append)
    edit = rebuild.Edit("e", ("x", "u"), {"rule": "r"}, "")

    class Made:
        edits = (edit,)

    try:
        for codes, expected in (((0, 0), True), ((0, 1), False)):
            given, allowed = iter(codes), []
            monkeypatch.setattr(rebuild, "main", lambda *args, out=print, given=given,
                                allowed=allowed, **more: allowed.append(
                                    more.get("allow_proposed")) or next(given))
            assert gates._rebuild(ctx) is expected
            # Over catalog@4 the records of both studies are proposed (ADR-030, decision 7).
            assert allowed == [True] * len(gates.REBUILD_STUDIES)
        monkeypatch.setattr(rebuild, "study", lambda root, name: Made())
        monkeypatch.setattr(rebuild, "old_build", lambda made: None)
        for written, again, expected in (({"a": 1}, {"a": 1}, True), ({"a": 1}, {"a": 2}, False),
                                         (None, {"a": 1}, False)):
            for name in gates.REBUILD_STUDIES:
                path = rebuild.default_folder(tmp_path, name) / "e.json"
                path.unlink(missing_ok=True)
                if written is not None:
                    rebuild.write(written, path)
            monkeypatch.setattr(rebuild, "run_edit",
                                lambda *args, again=again, **kwargs: dict(again))
            assert gates._rebuild_again(ctx) is expected, (written, again)
    finally:
        ctx.close()
    assert any("DIFFERENT" in line for line in said)


def test_std2d_gate_has_the_checks_of_plan_13_4():
    """PLAN.md section 13.4, std-2's gate on the frozen version 3 (ADR-027): by result, the
    matrix and the records, the matrix made again in full, and the planted defects."""
    names = [check.name for check in gates.GATES["std-2d"]]
    for needed in ("by result", "matrix", "reproducible", "planted defects", "unit tests",
                   "cache untouched", "ASCII"):
        assert needed in names
    assert names[0] == "environment"
    assert names.index("matrix") < names.index("reproducible")
    assert gates.SEPARATION_DEFECTS == ("C1-sep01", "S1-rebuild", "S2-record", "S3-reach",
                                        "A1-adsl")


def test_the_matrix_checks_of_the_gate_fail(tmp_path, monkeypatch):
    """std-2d (ADR-027): the check "matrix" fails on a problem of the matrix and on a record
    that does not hold it; "reproducible" fails when the matrix built in full is not the
    same bytes as the one the check "matrix" made in this run, or when it made none (a file
    an earlier run left is not compared: review F8)."""
    from specfirst.gen import separate

    said: list[str] = []
    ctx = gates.Context(tmp_path, "demo", said.append)

    def matrix(problems=(), klass="separated") -> dict:
        return {"study": "s", "data": "d", "units": ["u"], "span": 30, "outputs": [],
                "decisions": [{"id": "x", "unit": "u", "class": klass}],
                "summary": {"decisions": 1, "builds": 2}, "review": [],
                "problems": list(problems), "vector": "own"}

    monkeypatch.setattr(separate, "lines", lambda made: ["a line"])
    try:
        for made, found, expected in ((matrix(), [], True), (matrix(["p"]), [], False),
                                      (matrix(), ["r"], False)):
            monkeypatch.setattr(separate, "own_matrix", lambda root, made=made: made)
            monkeypatch.setattr(separate, "record_problems", lambda root, m, found=found: found)
            assert gates._own_matrix(ctx) is expected
        assert ctx.made[gates.OWN_MATRIX] == separate.dumps(matrix())
        for again, expected in ((matrix(), True), (matrix(klass="unseparated"), False)):
            monkeypatch.setattr(separate, "own_matrix",
                                lambda root, rebuilt=True, again=again: again)
            assert gates._own_matrix_full(ctx) is expected
        ctx.made.clear()
        separate.write(matrix(), gates._own_matrix_path(tmp_path))
        assert gates._own_matrix_full(ctx) is False
    finally:
        ctx.close()
    assert any("NOT the same bytes" in line for line in said)
    assert any(line.startswith("differs: x (u): class") for line in said)
    assert said[-1] == "no matrix to compare with: the check 'matrix' made none in this run"


PINNED = {"records": 75, "adam_covered": 18, "adam_not_covered": 0}


def test_the_by_result_check_of_the_gate_fails_on_a_defect(tmp_path, monkeypatch):
    """std-2a (ADR-025, review F13): the gate's check by result fails when the check fails,
    when a record of ADaM is not covered, and when a second check differs in any part of the
    report, the other values included (rule R4). From catalog-4d (part 4d2) it pins the
    pilot's counts: 18 covered, none not covered (17 and one set aside under `rows` before
    the socket of rows: ADR-025, the amendment under ADR-051, step 2)."""
    import json

    from specfirst.machine import byresult

    def report(**changes) -> dict:
        found = {"kit": "k", "standard": ["catalog@2", "open-default@2"], "passed": True,
                 "problems": [], "counts": dict(PINNED),
                 "decisions": [], "groups": [], "joint": {"level": "same"},
                 "others": [{"id": "x", "level": "changed", "cells": 3}],
                 "held_by_others": []}
        found.update(changes)
        return found

    class Again:
        def __init__(self, data: dict):
            self.data = data

        def as_dict(self) -> dict:
            return self.data

    said: list[str] = []
    ctx = gates.Context(tmp_path, "demo", said.append)
    try:
        for code, first, second, expected in (
                (0, report(), report(), True),
                (1, report(passed=False), report(passed=False), False),
                (0, report(counts={**PINNED, "adam_covered": 17, "adam_not_covered": 1}),
                 report(counts={**PINNED, "adam_covered": 17, "adam_not_covered": 1}), False),
                # The record that selects rows not counted as covered: set aside, or gone.
                (0, report(counts={**PINNED, "adam_covered": 17, "rows": 1}),
                 report(counts={**PINNED, "adam_covered": 17, "rows": 1}), False),
                (0, report(counts={**PINNED, "adam_covered": 17}),
                 report(counts={**PINNED, "adam_covered": 17}), False),
                (0, report(), report(others=[{"id": "x", "level": "same", "cells": 0}]), False),
                # std-2c2: a record held by an other value in one check only.
                (0, report(), report(held_by_others=[["x", "u"]]), False)):
            def run(root, kit, others=False, out_file=None, out=print, code=code, first=first):
                assert others
                out_file.parent.mkdir(parents=True, exist_ok=True)
                out_file.write_text(json.dumps(first), encoding="ascii")
                return code

            def check(root, kit, others=False, out=print, second=second):
                assert others
                return Again(second)

            monkeypatch.setattr(byresult, "run", run)
            monkeypatch.setattr(byresult, "check", check)
            assert gates._by_result(ctx) is expected, (code, first, second)
    finally:
        ctx.close()
    assert any(line.endswith("no, others differ") for line in said), said
    assert "by result: the counts adam_covered 18, adam_not_covered 0: as pinned" in said
    assert any(line.endswith("no, adam_covered 17, not 18") for line in said), said


def junit(tmp_path, body: str):
    path = tmp_path / "report.xml"
    path.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<testsuites><testsuite name="pytest">\n'
        + textwrap.dedent(body)
        + "</testsuite></testsuites>\n",
        encoding="utf-8",
    )
    return path


PASSED = """
<testcase classname="tests.evidence.test_evidence" name="test_evidence[E1]" time="1.0" />
<testcase classname="tests.evidence.test_evidence" name="test_evidence[E24]" time="1.0" />
"""


def test_junit_all_required_passed(tmp_path):
    assert junit_problems(junit(tmp_path, PASSED), ("E1", "E24")) == []


def test_junit_skipped_test_is_a_problem(tmp_path):
    body = PASSED.replace(
        'name="test_evidence[E24]" time="1.0" />',
        'name="test_evidence[E24]" time="0.0"><skipped message="no cache" /></testcase>',
    )
    assert junit_problems(junit(tmp_path, body), ("E1", "E24")) == ["test_evidence[E24]: skipped"]


def test_junit_failed_test_is_a_problem(tmp_path):
    body = PASSED.replace(
        'name="test_evidence[E1]" time="1.0" />',
        'name="test_evidence[E1]" time="1.0"><failure message="mismatch" /></testcase>',
    )
    assert junit_problems(junit(tmp_path, body), ("E1", "E24")) == ["test_evidence[E1]: failure"]


def test_junit_required_test_that_did_not_run_is_a_problem(tmp_path):
    problems = junit_problems(junit(tmp_path, PASSED), ("E1", "E24", "E26"))
    assert problems == ["required test [E26] did not run"]


def test_junit_missing_report_is_a_problem(tmp_path):
    assert junit_problems(tmp_path / "absent.xml", ("E1",)) != []


def test_issue43_gate_holds_the_texts(tmp_path, monkeypatch):
    """Issue #43 (ADR-032): the gate pins, per output with a CSR reference, how many texts
    are the CSR's, how many the catalogue accepts by entry, and how many are classified."""
    names = [check.name for check in gates.GATES["issue-43"]]
    assert names[0] == "environment" and names[-2:] == ["cache untouched", "ASCII"]
    assert {"frozen", "catalogue", "completeness", "efficacy", "efficacy 5b", "texts",
            "planted defects"} <= set(names)
    assert names.index("P1 determinism") < names.index("completeness") < names.index(
        "texts") < names.index("planted defects")
    assert {"D15-texts", "D16-completeness", "D18-unconfirmed"} <= set(gates.ISSUE43_DEFECTS)
    assert set(gates.TEXTS) == {*gates.EFFICACY_GRIDS, *gates.REAL5B_GRIDS}

    from specfirst.machine import build

    def count(output: str, **changed) -> dict:
        number, identical, entries, classified, _ = gates.TEXTS[output]
        accepted = sum(entries.values())
        texts = {"identical": identical, "accepted": accepted,
                 "differs": number - identical - accepted, "entries": dict(entries),
                 "classified": classified}
        return {"output": output, "reference": "csr", "problems": 0,
                "texts": {**texts, **changed.pop("texts", {})}, **changed}

    every = [count(name) for name in sorted(gates.TEXTS)]
    said: list[str] = []
    ctx = gates.Context(tmp_path, "demo", said.append)
    try:
        for given, passes, expected in (
            (every, True, True),
            (every, False, False),  # the check of the build itself failed
            # A footnote that differs and has no class.
            ([*every[:4], count("Out14-3-13", texts={"classified": 0})], True, False),
            # A footnote of 14-3.01 that the catalogue no longer accepts.
            ([count("Out14-3-01", texts={"accepted": 3, "differs": 1, "entries": {
                "same_analysis_set": 1, "footnote_reworded": 2}}), *every[1:]], True, False),
            # Accepted by another entry than the gate pins.
            ([count("Out14-3-01", texts={"entries": {"same_analysis_set": 1,
                                                     "case_and_punctuation": 3}}), *every[1:]],
             True, False),
            ([count("Out14-3-01", problems=1), *every[1:]], True, False),
            (every[:4], True, False),  # an output is not compared
            # An output without a CSR reference is no text of this gate.
            ([*every, {"output": "Out14-1-1", "reference": "ars", "problems": 0}], True, True),
        ):
            monkeypatch.setattr(build, "display_checks",
                                lambda *args, g=given, p=passes, **kwargs: (p, g))
            assert gates._texts(ctx) is expected, given
    finally:
        ctx.close()
    assert any("texts: 5 outputs, 42 texts; accepted by entry: footnote_reworded 10, "
               "same_analysis_set 5" in line for line in said)
    assert any("texts: Out14-3-13: 8 texts, 6 identical, 1 accepted (same_analysis_set 1), "
               "1 differ, 1 of them with one class and a proof" in line for line in said)


def test_issue39_gate_holds_the_reference_records():
    """Issue #39, items 1, 2 and 4 (ADR-032): the records and the sign-offs, the class of
    a reference made by another method, and their planted defects."""
    names = [check.name for check in gates.GATES["issue-39"]]
    assert names[0] == "environment" and names[-2:] == ["cache untouched", "ASCII"]
    assert names.index("P1 determinism") < names.index("references") < names.index(
        "method class") < names.index("planted defects")
    assert gates.ISSUE39_DEFECTS == ("D17-references", "D18-unconfirmed")
