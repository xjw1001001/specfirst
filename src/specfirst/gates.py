"""`specfirst gate <wp>`: one command decides whether a work package is done.

A gate is a list of checks (PLAN.md section 13). It exits 0 only when every
check passes. Everything it prints also goes to build/gates/<wp>/gate.log,
which the report of the work package quotes (rule R8).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from specfirst import asciicheck, doctor, fetch, pushcheck, repogate, resources, unitparts
from specfirst.compile import gate as std1
from specfirst.paths import build_dir, git_env

# The evidence tests the base-0 gate must see pass (PLAN.md section 13.2).
BASE0_EVIDENCE = ("E1", "E2-E3", "E4", "E24", "E25-csr", "E25-single", "E26", "E27")

# real-1 (PLAN.md section 13.3): the kit of the pilot study, the line P2 must
# print for it (E1), and the tests behind ADR-001.
PILOT = "cdiscpilot01"
# Over catalog@4 the pilot's records and SEP01's are proposed: the gates that build them
# pass --allow-proposed (ADR-030, decision 7; `_allowing`).
P1_COMMAND = f"specfirst check {PILOT} --twice --allow-proposed (its first part)"
PILOT_P2 = "TOTAL cells=9119605 mismatched=0"
REAL1_PILOT_TESTS = ("A1-resolve", "A2-runner", "A3-lineage", "A4-unread", "A5-adapted")


# build/gates/<wp>/progress.jsonl: the resume points of a gate run (issue #54). One
# line when the run starts, one when a check starts and one when it ends, one when the
# run ends. A fresh agent reads the last lines to see where a run stopped. It is for
# diagnosis only: the gate of record still runs whole (docs/decisions/ADR-034.md).
PROGRESS = "progress.jsonl"


class Context:
    def __init__(self, root: Path, wp: str, echo: Callable[[str], None] = print):
        self.root = root
        self.wp = wp
        self.log_dir = build_dir(root) / "gates" / wp
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._log = open(self.log_dir / "gate.log", "w", encoding="utf-8", newline="\n")
        self._echo = echo
        # What one check of this run hands to a later one (std-2d: the matrix's text).
        self.made: dict[str, str] = {}
        # A new progress file for each run, as for gate.log.
        self.progress_path = self.log_dir / PROGRESS
        self.progress_path.write_bytes(b"")
        self.commit = "unknown"

    def progress(self, **fields: object) -> None:
        """Append one line to progress.jsonl.

        The file is opened, written and closed for each line: the line of a
        check that was started is on disk when the run is killed inside it.
        """
        line = json.dumps({"wp": self.wp, "commit": self.commit, **fields}, sort_keys=True)
        with open(self.progress_path, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")

    def out(self, line: str = "") -> None:
        self._echo(line)
        self._log.write(line + "\n")
        self._log.flush()

    def command(self, argv: list[str], env: dict[str, str] | None = None) -> int:
        """Run a command in the checkout; its output goes to the gate output."""
        merged = dict(os.environ, PYTHONUNBUFFERED="1", **(env or {}))
        process = subprocess.Popen(
            argv,
            cwd=self.root,
            env=merged,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        assert process.stdout is not None
        for line in process.stdout:
            self.out(line.rstrip("\n"))
        return process.wait()

    def close(self) -> None:
        self._log.close()


@dataclass(frozen=True)
class Check:
    name: str
    shows: str  # what a person would type to run the same check
    run: Callable[[Context], bool]


def junit_problems(xml_path: Path, required: tuple[str, ...]) -> list[str]:
    """Why a pytest JUnit report does not prove that the required tests passed.

    A skipped test is a problem: a gate never passes by skipping.
    """
    if not xml_path.is_file():
        return [f"no test report at {xml_path}"]
    outcome: dict[str, str] = {}
    for case in ET.parse(xml_path).getroot().iter("testcase"):
        bad = [child.tag for child in case if child.tag in ("failure", "error", "skipped")]
        outcome[case.get("name", "")] = bad[0] if bad else "passed"
    problems = [f"{name}: {state}" for name, state in sorted(outcome.items()) if state != "passed"]
    for test_id in required:
        if not any(_ran(test_id, name) for name in outcome):
            problems.append(f"required test [{test_id}] did not run")
    return problems


def _environment(ctx: Context) -> bool:
    """Drift first (rule R3): the environment is the one the lock files describe."""
    return doctor.run(ctx.root, ctx.out) == 0


def _pins(ctx: Context) -> bool:
    # Every pin, whatever the environment says: a gate verifies a source behind terms too
    # (ADR-035, decision 5).
    return fetch.run(ctx.root, verify_only=True, out=ctx.out, ci=False) == 0


def _lint(ctx: Context) -> bool:
    return ctx.command([sys.executable, "-m", "ruff", "check", "."]) == 0


def _unit_tests(ctx: Context) -> bool:
    """Every test of the unit suite, in parts at the same time (ADR-034, fifth amendment)."""
    ctx.out("by hand: python -m specfirst.unitparts (the same tests, in the same parts)")
    return unitparts.run(ctx.root, ctx.out)


def _evidence(ctx: Context) -> bool:
    report = ctx.log_dir / "evidence.xml"
    report.unlink(missing_ok=True)
    code = ctx.command(
        [sys.executable, "-m", "pytest", "tests/evidence", "-m", "evidence", "-s", "-q",
         f"--junitxml={report}"],
        env={"SPECFIRST_STRICT": "1"},
    )
    problems = junit_problems(report, BASE0_EVIDENCE)
    for problem in problems:
        ctx.out(f"evidence: {problem}")
    return code == 0 and not problems


def _r_packages(ctx: Context) -> bool:
    return doctor.load_r_packages(ctx.root, ctx.out)


def _ascii(ctx: Context) -> bool:
    return asciicheck.check(ctx.root, ctx.out) == 0


def _root_check(run: Callable[[Path, Callable[[str], None]], bool]) -> Callable[[Context], bool]:
    """A check that takes the checkout and a line printer."""
    return lambda ctx: run(ctx.root, ctx.out)


# import-1 (issue #69, docs/decisions/ADR-052.md): the tests that must have run, by name.
IMPORT1_PLANTS = (
    "test_an_arm_in_dm_but_not_in_ta",
    "test_dose_units_that_differ_within_an_arm_are_not_converted",
    "test_dose_units_that_differ_between_the_arms",
    "test_a_refused_folder_leaves_nothing",  # two files of one domain among its plants
    "test_a_truncated_transport_file_is_refused",
    "test_a_file_changed_after_the_import_stops_every_command",
    "test_a_pdf_without_text_and_a_damaged_one_are_refused",
    "test_an_out_that_is_refused",
    "test_a_paragraph_without_an_anchor_is_found",
    "test_every_character_is_written_or_marked",
    "test_a_numbered_list_is_no_heading_without_a_table_of_contents",
    "test_a_failure_half_way_leaves_nothing",
    "test_no_connection_is_opened",
    "test_no_task_without_the_flag",
    "test_each_reader_command_stops_without_the_flag",
    "test_what_needs_gold_refuses_an_imported_kit",
    "test_a_last_row_that_ends_in_blank_texts_is_read",
    "test_a_transport_file_in_utf_8_is_said_to_be_one",
    "test_a_number_that_would_change_is_refused",
    "test_a_number_that_rises_with_the_pages_is_no_page_number_by_itself",
    "test_what_is_left_out_is_named_with_its_pages",
    "test_a_synopsis_that_lists_the_sections_does_not_take_their_headings",
    "test_a_title_far_from_the_page_of_its_entry_gets_no_heading",
    "test_a_value_that_equals_the_number_of_its_page_stays",
    "test_a_constant_header_goes_once_a_page",
    "test_a_title_on_the_page_before_that_of_its_entry_gets_no_heading",
    "test_pages_that_the_contents_do_not_settle_give_no_heading",
    "test_a_text_without_pages_has_the_headings_that_stand_once",
    "test_no_numbered_entry_of_the_contents_goes_unsaid",
    "test_a_place_on_few_pages_is_no_place_of_the_page_number",
    "test_placebo_before_an_active_dose_is_open",
    "test_a_placebo_arm_with_a_dose_is_open",
    "test_a_placebo_arm_without_a_dose_is_quiet",
    "test_one_record_without_a_dose_is_open_beside_the_dose",
    "test_a_missed_day_is_no_level_and_a_treatment_has_one_case",
    "test_a_hit_is_shown_by_its_place_and_its_file",
    "test_a_reader_may_write_what_the_readme_repeats_of_the_documents",
    "test_a_canary_of_an_imported_kit_is_named_and_not_shown",
    "test_a_command_started_inside_the_kit",
    "test_a_kit_yaml_with_a_character_that_is_not_ascii",
    "test_a_second_treatment_leaves_the_dose_open",
    "test_an_extension_on_one_dose_leaves_the_arms_it_levels_open",
    "test_any_mark_alone_makes_a_kit_an_imported_one",
    "test_a_build_that_cannot_start",
    "test_no_round_is_run_or_recorded_on_an_imported_kit",
    "test_the_screen_shows_no_text_that_a_reader_quotes",
    "test_the_walk_finds_the_commands",
    "test_every_argument_refuses_an_imported_kit_or_is_named")
IMPORT1_PUBLIC = (
    "test_p1_the_tables_of_the_pilot_are_those_of_its_kit",
    "test_p1_the_drafted_arms_are_those_the_pilot_states",
    "test_p2_dataset_json_and_transport_files_of_lzzt_agree",
    "test_p3_public_sas7bdat_files", "test_p3_a_cut_sas7bdat_file_is_refused",
    "test_p4_public_documents")
IMPORT1_TABLE = (
    "test_g1_the_tables_are_those_of_the_kit",
    "test_g2_the_same_folder_twice_gives_the_same_bytes",
    "test_g3_the_gold_decisions_give_the_gold_table",
    "test_g4_what_nobody_confirmed_is_not_built", "test_g5_compile_takes_the_columns_of_the_kit")


def _import1(report: str, required: tuple[str, ...], *files: str) -> Callable[[Context], bool]:
    """Test files of import-1, strictly: none may fail or be skipped (CI has no poppler, so
    its run skips the PDF tests), and each test named must have run."""
    def run(ctx: Context) -> bool:
        xml = ctx.log_dir / report
        xml.unlink(missing_ok=True)
        code = ctx.command([sys.executable, "-m", "pytest", *files, "-s", "-q",
                            f"--junitxml={xml}"], env={"SPECFIRST_STRICT": "1"})
        problems = junit_problems(xml, ())
        if xml.is_file():
            ran = {case.get("name", "").split("[")[0]
                   for case in ET.parse(xml).getroot().iter("testcase")}
            problems += [f"{name} did not run" for name in required if name not in ran]
        for problem in problems:
            ctx.out(f"import-1: {problem}")
        return code == 0 and not problems
    return run


def _progressgate(name: str) -> Callable[[Path, Callable[[str], None]], bool]:
    """A check of specfirst.progressgate (gates site-1, site-2), imported when it runs."""
    def run(root: Path, out: Callable[[str], None]) -> bool:
        from specfirst import progressgate

        return getattr(progressgate, name)(root, out)
    return run


# ops-1 (issues #49 and #54, review finding N1 of clone-cleanup): the tests that
# plant a defect for each acceptance point. The gate holds them to have run and
# passed, none skipped.
OPS_TEST_FILES = ("tests/unit/test_resources.py", "tests/unit/test_gate_progress.py",
                  "tests/unit/test_clean_clone.py", "tests/unit/test_pushcheck.py",
                  "tests/unit/test_unitparts.py",
                  "tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_"
                  "core_runs",
                  "tests/unit/test_gen_gate.py::test_runs_of_core_are_counted_by_the_processors_"
                  "of_the_slot")
OPS_ACCEPTANCE = (
    # issue #54
    "test_a_planted_small_statvfs_refuses_the_job",
    "test_a_refused_job_does_no_work",
    "test_under_the_floor_nothing_is_cloned",
    "test_of_two_heavy_jobs_the_second_waits_then_runs",
    "test_a_second_job_waits_for_the_lock_then_runs",
    "test_the_lock_is_freed_when_its_holder_is_killed",
    "test_a_run_that_is_killed_names_the_check_it_stopped_in",
    # review finding N1 of clone-cleanup
    "test_a_process_left_behind_keeps_neither_the_script_nor_the_lock",
    # issue #49
    "test_a_planted_host_path_in_a_new_commit_is_found",
    "test_the_hook_stops_a_push_with_a_planted_path_and_lets_a_clean_one_through",
    "test_the_same_path_already_on_the_remote_does_not_fail_after_a_rebase",
    "test_a_new_branch_with_no_remote_tip_scans_only_its_own_commits",
    "test_ci_fails_on_the_planted_path_when_the_hook_was_skipped",
    # the amendment of ADR-034: two slots of the heavy lock, and a lock of CORE
    "test_with_slot_0_held_a_second_job_takes_slot_1_at_once",
    "test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed",
    "test_under_the_reserve_slot_1_is_let_go_and_the_job_waits_for_slot_0",
    "test_a_job_under_a_wrapper_of_slot_1_takes_no_slot",
    "test_a_job_runs_on_the_processors_of_its_slot",
    "test_with_slot_0_held_the_script_takes_slot_1",
    "test_a_process_left_behind_keeps_neither_slot",
    "test_the_script_and_its_gate_run_on_the_processors_of_the_slot",
    "test_two_runs_of_core_never_overlap",
    "test_the_core_step_holds_the_core_lock_while_core_runs",
    # lesson 126: a slot the clean-clone script holds is not reported free
    "test_a_lock_kept_after_its_taker_ended_is_held",
    # review pass 3 of the amendment: the floor and reserve of slot 1, a wrapper of slot 1
    "test_slot_1_asks_the_floor_of_the_job_and_4_gb_more",
    "test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone",
    "test_the_script_wrapped_by_hand_in_slot_1_leaves_no_slot_behind",
    # the second amendment: four slots, the queue by hand named, cancel, CORE by the slot
    "test_the_slots_are_the_lock_and_a_numbered_file_beside_it",
    "test_slots_2_and_3_run_on_processors_8_to_15",
    "test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not",
    "test_cancel_stops_a_waiting_job_of_this_checkout_and_says_so",
    "test_cancel_stops_only_its_own_job_and_by_its_exact_name",
    "test_cancel_stops_a_holder_only_with_holder",
    "test_cancel_stops_no_process_but_the_one_recorded",
    "test_runs_of_core_are_counted_by_the_processors_of_the_slot",
    # the third amendment (ops-2): the waiters take the slots in the order they came
    "test_a_later_job_does_not_take_a_slot_before_an_older_waiter",
    "test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody",
    "test_a_free_slot_with_no_waiter_is_taken_at_once_and_no_ticket_written",
    "test_waiters_take_the_slots_in_the_order_they_came_and_doctor_lists_them",
    "test_a_waiter_refused_at_the_limit_says_who_is_ahead_and_removes_its_ticket",
    "test_a_waiter_whose_ticket_is_removed_writes_it_again",
    "test_a_waiter_that_cannot_write_its_ticket_says_so_and_waits_without_a_place",
    "test_no_ticket_is_written_without_the_start_of_its_process",
    "test_the_helper_of_the_script_waits_in_the_queue_for_the_script",
    # the fifth amendment (ops-3): the unit suite in parts
    "test_every_collected_test_runs_once_and_the_total_reads_as_pytest_writes_it",
    "test_a_collected_test_that_did_not_run_is_named",
    "test_a_test_that_ran_twice_is_named",
    "test_a_file_that_the_split_leaves_out_is_named",
    "test_a_part_that_ends_without_a_report_fails_and_names_the_test_it_was_in",
    "test_a_part_with_a_bad_exit_code_fails_although_its_tests_passed",
    "test_a_test_that_fails_fails_the_check_with_its_output",
    "test_an_error_while_collecting_fails_and_no_part_starts",
    "test_a_part_ended_by_a_signal_fails_and_is_named",
    "test_a_part_that_hangs_is_stopped_with_every_process_under_it",
    "test_strict_turns_a_skip_into_a_failure_in_every_part",
    "test_the_split_depends_on_the_names_and_the_weights_alone",
    "test_the_number_of_parts_at_a_time_changes_no_part",
    "test_each_part_has_a_temporary_folder_of_its_own_not_beside_the_checkout",
    "test_with_memory_short_the_parts_run_one_after_the_other_and_all_of_them",
    "test_the_parts_stay_on_the_processors_of_the_slot",
    "test_the_check_of_a_gate_runs_the_parts",
)


def ops_problems(xml: Path) -> list[str]:
    """Why a JUnit report of the ops tests does not show that the acceptance points hold.

    A test that failed or was skipped is a problem, and so is an acceptance
    test that the report does not name: a test that was renamed or deleted
    would otherwise leave the gate green.
    """
    problems = junit_problems(xml, ())
    if xml.is_file():
        ran = {case.get("name", "").split("[")[0]
               for case in ET.parse(xml).getroot().iter("testcase")}
        problems += [f"the acceptance test {name} did not run"
                     for name in OPS_ACCEPTANCE if name not in ran]
    return problems


def _ops_tests(ctx: Context) -> bool:
    xml = ctx.log_dir / "ops-tests.xml"
    xml.unlink(missing_ok=True)
    code = ctx.command([sys.executable, "-m", "pytest", *OPS_TEST_FILES, "-q",
                        f"--junitxml={xml}"])
    problems = ops_problems(xml)
    ctx.out(f"{len(OPS_ACCEPTANCE)} acceptance tests named, {len(problems)} problems")
    for problem in problems:
        ctx.out(f"ops tests: {problem}")
    return code == 0 and not problems


def _pair_check(run: Callable[..., bool], pair: tuple[str, str] = std1.NEXT
                ) -> Callable[[Context], bool]:
    """A check of std-1 run on a pair of ADR-020: (catalog@2, open-default@2) unless named."""
    return lambda ctx: run(ctx.root, ctx.out, pair)


_FIRST = "--catalog catalog@1 --house open-default@1"


def _catalog2() -> tuple[Check, ...]:
    """The checks of the gates catalog-2a and catalog-2b (ADR-020, decision 9)."""
    pair = "--catalog catalog@2 --house open-default@2"
    return (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("frozen", "specfirst.compile.gate.frozen_check", _root_check(std1.frozen_check)),
        Check("catalog", f"specfirst catalog {pair}", _pair_check(std1.catalog_check)),
        Check("public sources", f"specfirst catalog --sources {pair}",
              _pair_check(std1.sources_check)),
        Check("round trip", f"specfirst catalog --roundtrip {pair}",
              _pair_check(std1.roundtrip_check)),
        Check("yamaa check", f"specfirst catalog --yamaa {pair}", _pair_check(std1.yamaa_check)),
        Check("yamaa run", f"specfirst catalog --run {pair}", _pair_check(std1.run_check)),
        Check("ARS schema", f"specfirst catalog --tables {pair}", _pair_check(std1.tables_check)),
        Check("house standard", f"specfirst house {pair}", _pair_check(std1.house_check)),
        Check("migration", "specfirst.compile.gate.migration_check: catalog@1 to catalog@2",
              _root_check(std1.migration_check)),
        Check("backlog", "specfirst.compile.gate.backlog_check", _root_check(std1.backlog_check)),
        Check("defaults", "specfirst.compile.gate.defaults_check: open-default@2",
              _root_check(std1.defaults_check)),
        Check("templates", "specfirst.compile.gate.templates_check: catalog@2, open-default@2",
              _root_check(std1.templates_check)),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    )


def _catalog3() -> tuple[Check, ...]:
    """The checks of the gate std-2c1 (ADR-024): those of catalog-2 on version 3, the
    migration from version 2, and the layout templates of version 3 against the grids of
    layout draft 0 on the kits of the gate gen-2a (decision 4)."""
    pair = "--catalog catalog@3 --house open-default@3"
    third = std1.THIRD
    return (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("frozen", "specfirst.compile.gate.frozen_check", _root_check(std1.frozen_check)),
        Check("catalog", f"specfirst catalog {pair}", _pair_check(std1.catalog_check, third)),
        Check("public sources", f"specfirst catalog --sources {pair}",
              _pair_check(std1.sources_check, third)),
        Check("round trip", f"specfirst catalog --roundtrip {pair}",
              _pair_check(std1.roundtrip_check, third)),
        Check("yamaa check", f"specfirst catalog --yamaa {pair}",
              _pair_check(std1.yamaa_check, third)),
        Check("yamaa run", f"specfirst catalog --run {pair}", _pair_check(std1.run_check, third)),
        Check("ARS schema", f"specfirst catalog --tables {pair}",
              _pair_check(std1.tables_check, third)),
        Check("house standard", f"specfirst house {pair}", _pair_check(std1.house_check, third)),
        Check("migration", "specfirst.compile.gate.migration_check: catalog@2 to catalog@3",
              lambda ctx: std1.migration_check(ctx.root, ctx.out, third, std1.NEXT[0])),
        Check("backlog", "specfirst.compile.gate.backlog_check", _root_check(std1.backlog_check)),
        Check("defaults", "specfirst.compile.gate.defaults_check: open-default@3",
              lambda ctx: std1.defaults_check(ctx.root, ctx.out, third)),
        Check("templates", "specfirst.compile.gate.templates_check: catalog@3, open-default@3",
              lambda ctx: std1.templates_check(ctx.root, ctx.out, third)),
        Check("layout v0", "specfirst.gen.layoutcheck: the AE summary of the kits of gen-2a",
              _layout_v0),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    )


def _standard(pair: tuple[str, str], before: str, *more: Check) -> tuple[Check, ...]:
    """The checks of the standard on a version pair by label, the migration from the version
    `before` among them; `more` are the gate's own, before the last two."""
    named = f"--catalog {pair[0]} --house {pair[1]}"
    return (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("frozen", "specfirst.compile.gate.frozen_check", _root_check(std1.frozen_check)),
        Check("catalog", f"specfirst catalog {named}", _pair_check(std1.catalog_check, pair)),
        Check("public sources", f"specfirst catalog --sources {named}",
              _pair_check(std1.sources_check, pair)),
        Check("round trip", f"specfirst catalog --roundtrip {named}",
              _pair_check(std1.roundtrip_check, pair)),
        Check("yamaa check", f"specfirst catalog --yamaa {named}",
              _pair_check(std1.yamaa_check, pair)),
        Check("yamaa run", f"specfirst catalog --run {named}",
              _pair_check(std1.run_check, pair)),
        Check("ARS schema", f"specfirst catalog --tables {named}",
              _pair_check(std1.tables_check, pair)),
        Check("house standard", f"specfirst house {named}",
              _pair_check(std1.house_check, pair)),
        Check("migration", f"specfirst.compile.gate.migration_check: {before} to {pair[0]}",
              lambda ctx: std1.migration_check(ctx.root, ctx.out, pair, before)),
        Check("backlog", "specfirst.compile.gate.backlog_check", _root_check(std1.backlog_check)),
        Check("defaults", f"specfirst.compile.gate.defaults_check: {pair[1]}",
              lambda ctx: std1.defaults_check(ctx.root, ctx.out, pair)),
        Check("templates", f"specfirst.compile.gate.templates_check: {pair[0]}, {pair[1]}",
              lambda ctx: std1.templates_check(ctx.root, ctx.out, pair)),
        *more,
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    )


def _catalog4(review: bool = False, design: bool = False) -> tuple[Check, ...]:
    """The checks of the gate catalog-4a (ADR-029, ADR-030): those of the standard on the
    pair of version 4 (a draft then, frozen on 2026-12-14) and the migration from version 3.
    The unit tests hold the new fields to planted defects: the review of a record, a
    provisional default, a known ambiguous wording, the subjects of ADSL on the tiny study,
    a threshold over the columns together. The slice stays on version 3 until part
    catalog-4d moves it to version 4, so the check "layout v0" of std-2c1 is not one of
    these. With `review` (catalog-4b), the
    check "review list" of ADR-030, decision 3: every point the data name is a heading of
    docs/state/sme-review.md that names the same decision. With `design` (catalog-4c),
    the check "stated design" of ADR-030, decision 5 on the pilot (`kitdesign.run`)."""
    return _standard(
        std1.FOURTH, std1.THIRD[0],
        *((Check("review list", "specfirst status --review", _review_list),) if review else ()),
        *((Check("stated design", f"specfirst.kitdesign.run: {PILOT}", _stated_design),)
          if design else ()))


def _catalog5() -> tuple[Check, ...]:
    """The checks of the gate catalog-5a (ADR-051, decision 3): those of catalog-4b on the
    pair of version 5, a draft until it is frozen, with the migration from version 4; and the
    check "columns without subjects" of its change c, whose data no gate kit has
    (`gen.emptyarms`). The slice and the kits stay on version 4 until part catalog-5d."""
    return _standard(
        std1.FIFTH, std1.FOURTH[0],
        Check("review list", "specfirst status --review", _review_list),
        Check("columns without subjects", "specfirst.gen.emptyarms.check: the tables of a "
              "planned arm without subjects against the hand calculation", _empty_arms))


def _empty_arms(ctx: Context) -> bool:
    from specfirst.gen import emptyarms

    return emptyarms.check(ctx.root, ctx.out)


def _stated_design(ctx: Context) -> bool:
    from specfirst import kitdesign

    return kitdesign.run(ctx.root, PILOT, ctx.out)


def _review_list(ctx: Context) -> bool:
    from specfirst.compile import reviewlist

    return reviewlist.check(ctx.root, ctx.out)


def _layout_v0(ctx: Context) -> bool:
    from specfirst.gen import layoutcheck

    return layoutcheck.check(ctx.root, ctx.out)


def _kit(ctx: Context) -> bool:
    """The pilot kit assembles from the cache at its pinned hashes; git holds no study data."""
    from specfirst import kit

    names = asciicheck.maintained_files(ctx.root)
    problems = kit.tracked_data_problems(ctx.root, names)
    for problem in problems:
        ctx.out(f"study data in git: {problem}")
    ctx.out(f"study data in git (E20): {len(names)} maintained files checked, "
            f"{len(problems)} problems")
    return kit.run_assemble(ctx.root, PILOT, ctx.out) == 0 and not problems


def _allowing(ctx: Context, name: str) -> bool:
    """ADR-030, decision 7: over catalog@4 nobody with a role of the catalog has confirmed
    the records of the pilot or of SEP01, so they are proposed; the gates that build them
    pass `--allow-proposed`, and the log says so (decided by the base session for the owner
    on 2026-12-14)."""
    ctx.out(f"{name}: its records are proposed (ADR-030, decision 7): built with "
            "--allow-proposed")
    return True


def _first_build(ctx: Context) -> Path:
    return build_dir(ctx.root) / "p1" / PILOT / "first"


def _p1(ctx: Context) -> bool:
    from specfirst.machine import build

    return build.determinism(ctx.root, PILOT, ctx.out, _allowing(ctx, PILOT))


def _p2(ctx: Context) -> bool:
    from specfirst.machine import build

    lines: list[str] = []

    def out(line: str) -> None:
        lines.append(line)
        ctx.out(line)

    passed = build.reproduction(ctx.root, PILOT, _first_build(ctx), out)
    if PILOT_P2 not in lines:
        ctx.out(f"P2: expected the line '{PILOT_P2}' (E1)")
        return False
    return passed


def _trace(ctx: Context) -> bool:
    from specfirst.machine import build

    return build.trace(ctx.root, PILOT, _first_build(ctx), ctx.out)


def _pilot_tests(ctx: Context) -> bool:
    report = ctx.log_dir / "pilot.xml"
    report.unlink(missing_ok=True)
    code = ctx.command(
        [sys.executable, "-m", "pytest", "tests/pilot", "-m", "evidence", "-s", "-q",
         f"--junitxml={report}"],
        env={"SPECFIRST_STRICT": "1"},
    )
    problems = junit_problems(report, REAL1_PILOT_TESTS)
    for problem in problems:
        ctx.out(f"pilot tests: {problem}")
    return code == 0 and not problems


# real-2 (PLAN.md section 13.3): the results the ARS example embeds, how many of
# them both engines must reproduce (E2), and the tests the gate must see pass.
PILOT_EXAMPLE = "common-safety-displays"  # the result set of the ARS example in kit.yaml
PILOT_EMBEDDED, PILOT_REPRODUCED = 3735, 3711
REAL2_PILOT_TESTS = (*REAL1_PILOT_TESTS, "A6-engine")
# fisher-limit is the only test of statement 6 of test.fisher.exact in R (the review of
# real-3a, F9): it must be seen to run, not only pass when it is there.
REAL2_METHOD_TESTS = ("python-vectors", "r-vectors", "exact-arithmetic", "fisher-r",
                      "fisher-limit")
REAL2_DEFECTS = ("D1-arms", "D2-set", "D3-quantile", "D4-subset", "D5-engines")


def _registry(ctx: Context) -> bool:
    from specfirst.machine import registry

    return registry.run(ctx.root, out=ctx.out) == 0


def _pytest(ctx: Context, folder: str, report: str, required: tuple[str, ...],
            env: dict[str, str] | None = None) -> bool:
    """Run the tests of a folder strictly: none may fail, be skipped or be missing."""
    xml = ctx.log_dir / report
    xml.unlink(missing_ok=True)
    code = ctx.command(
        [sys.executable, "-m", "pytest", folder, "-s", "-q", f"--junitxml={xml}"],
        env={"SPECFIRST_STRICT": "1", **(env or {})},
    )
    problems = junit_problems(xml, required)
    for problem in problems:
        ctx.out(f"{folder}: {problem}")
    return code == 0 and not problems


def _method_vectors(ctx: Context) -> bool:
    return _pytest(ctx, "tests/methods", "methods.xml", REAL2_METHOD_TESTS)


def _pilot_tests_2(ctx: Context) -> bool:
    return _pytest(ctx, "tests/pilot", "pilot.xml", REAL2_PILOT_TESTS)


def _defects(ctx: Context) -> bool:
    return _pytest(ctx, "tests/defects", "defects.xml", REAL2_DEFECTS)


def _results(ctx: Context) -> bool:
    """Both engines reproduce the embedded results, with nothing unexplained, and agree."""
    from specfirst.machine import build

    passed, counts = build.result_checks(ctx.root, PILOT, _first_build(ctx), ctx.out)
    # The counts of E2 are those of the ARS example; the kit's other result sets
    # (real-5a: our own event, which embeds nothing) are checked by result_checks too.
    counts = [count for count in counts if count["set"] == PILOT_EXAMPLE]
    engines = {count["engine"] for count in counts}
    if engines != {"Python", "R"}:
        ctx.out(f"results: expected the engines Python and R, found {sorted(engines)}")
        return False
    for count in counts:
        if count["total"] != PILOT_EMBEDDED or count["reproduced"] < PILOT_REPRODUCED:
            ctx.out(f"results: the {count['engine']} engine reproduces {count['reproduced']} of "
                    f"{count['total']}; the gate asks for at least {PILOT_REPRODUCED} of "
                    f"{PILOT_EMBEDDED} (E2)")
            passed = False
    return passed


def _gen(name: str) -> Callable[[Context], bool]:
    """A check of the generator (specfirst.gen.gate), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.gen import gate

        return getattr(gate, name)(ctx.root, ctx.out)
    return run


def _gen2(name: str) -> Callable[[Context], bool]:
    """A check of the kits of generated studies (specfirst.gen.gate2), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.gen import gate2

        return getattr(gate2, name)(ctx.root, ctx.out)
    return run


def _gen3(name: str) -> Callable[[Context], bool]:
    """A check of the documents of generated kits (specfirst.gen.gate3), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.gen import gate3

        return getattr(gate3, name)(ctx.root, ctx.out)
    return run


def _gen3b(name: str) -> Callable[[Context], bool]:
    """A check of the phrasing families and the documents of every M1 unit
    (specfirst.gen.gate3b), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.gen import gate3b

        return getattr(gate3b, name)(ctx.root, ctx.out)
    return run


# real-3a (ADR-005, decision 1): the outputs of the ARS example that are built as
# grids, each with its cells, the results they show and the results the example gives
# no formatted value for (their cells are not compared); and the planted defects of the
# display and of its trace. Issue #31 adds the demographics and the table by organ class
# and term (ADR-022): the example embeds one Fisher p-value per test analysis, so most
# p-values of the latter have no formatted value. real-3 adds the vital signs, horizontal
# and vertical: the five outputs of the example.
PILOT_GRIDS = {"Out14-1-1": (104, 147, 0), "Out14-3-1-1": (27, 51, 0),
               "Out14-3-2-1": (1275, 1940, 408), "Out14-3-3-1a": (1590, 2019, 0),
               "Out14-3-3-1b": (1515, 2019, 0)}
REAL3A_DEFECTS = (*REAL2_DEFECTS, "D6-proofs", "D7-display", "D8-trace", "D18-unconfirmed")


def _grids(ctx: Context) -> bool:
    """Every cell text is the reference's formatted value, or its difference has one class."""
    from specfirst.machine import build

    passed, counts = build.display_checks(ctx.root, PILOT, _first_build(ctx), ctx.out)
    # The outputs of the ARS example; the efficacy tables of real-5a are judged by
    # display_checks too, and counted by the gate real-5a.
    found = {count["output"]: count for count in counts if count["set"] == PILOT_EXAMPLE}
    if set(found) != set(PILOT_GRIDS):
        ctx.out(f"grids: the kit builds {sorted(found)}, the gate asks for {sorted(PILOT_GRIDS)}")
        return False
    for output, (cells, results, unformatted) in PILOT_GRIDS.items():
        count = found[output]
        if (count["cells"], count["results"], count["no_reference"]) != (
                cells, results, unformatted) or (
                count["equal"] + count["classified"] + count["uncompared"] != cells):
            ctx.out(f"grids: {output}: {count['cells']} cells show {count['results']} results; "
                    f"{count['equal']} equal the reference, {count['classified']} differ with "
                    f"one class, {count['no_reference']} results have no formatted value in "
                    f"the reference. The gate asks for {cells} cells that show {results} "
                    f"results, {unformatted} of them without a formatted value, and every "
                    "other cell equal or with one classified difference")
            passed = False
    return passed


def _defects_3a(ctx: Context) -> bool:
    return _pytest(ctx, "tests/defects", "defects.xml", REAL3A_DEFECTS)


# real-5a (ADR-012, ADR-015): the three efficacy tables of the part, each with its
# result set, its CSR table, its cells and the cells the CSR prints in; the classes of
# their differences are counted, not fixed (the owner reviews them at N2). real-5b adds
# two tables; each gate counts its own (the others are judged by display_checks too).
EFFICACY_SET = "efficacy-adas"
EFFICACY_GRIDS = {"Out14-3-01": (EFFICACY_SET, "14-3.01", 51, 40),
                  "Out14-3-03": (EFFICACY_SET, "14-3.03", 51, 40),
                  "Out14-3-05": (EFFICACY_SET, "14-3.05", 51, 40)}
REAL5A_METHOD_TESTS = (*REAL2_METHOD_TESTS, "model-vectors")
REAL5A_DEFECTS = (*REAL3A_DEFECTS, "D9-efficacy", "D10-trace-model")
# real-5b (ADR-012, amendment of real-5b to ADR-015): Table 14-3.11, the mixed model for
# repeated measures, and Table 14-3.13, CIBIC+ with the CMH test.
REAL5B_GRIDS = {"Out14-3-11": (EFFICACY_SET, "14-3.11", 24, 15),
                "Out14-3-13": ("efficacy-cibic", "14-3.13", 100, 78)}
REAL5B_DEFECTS = (*REAL5A_DEFECTS, "D11-efficacy-5b", "D12-cmh-engines")


def _efficacy_of(grids: dict[str, tuple[str, str, int, int]],
                 differences: dict[str, tuple[dict[str, int], int]] | None = None
                 ) -> Callable[[Context], bool]:
    """Every printed cell of the tables equals the CSR, or has exactly one class with a
    proof that holds. `differences`: per output the cells classified by each kind of proof
    and the texts with a class, when a gate pins them (real-5)."""
    def check(ctx: Context) -> bool:
        from specfirst.machine import build

        passed, counts = build.display_checks(ctx.root, PILOT, _first_build(ctx), ctx.out)
        found = {count["output"]: count for count in counts
                 if count["output"] in grids and count["set"] == grids[count["output"]][0]}
        if set(found) != set(grids):
            ctx.out(f"efficacy: the kit builds {sorted(found)} of the tables the gate asks "
                    f"for, {sorted(grids)}")
            return False
        classes: dict[str, int] = {}
        for output, count in sorted(found.items()):
            _, table, cells, printed = grids[output]
            if count.get("reference") != "csr" or (count["cells"], count["printed"]) != (
                    cells, printed) or count["problems"] or (
                    count["equal"] + count["classified"] != count["cells"]):
                ctx.out(f"efficacy: {output}: {count}. The gate asks for {cells} cells against "
                        f"CSR Table {table}, {printed} of them printed, each equal or with one "
                        "classified difference, and no problem")
                passed = False
            if differences is not None:
                held = (count["proofs"], count["texts"]["classified"])
                if held != differences[output]:
                    ctx.out(f"efficacy: {output}: classified cells by proof and classified "
                            f"texts {held}. The gate asks for {differences[output]}: gold's "
                            "rule and the CSR's differ there")
                    passed = False
            for name, number in count["classes"].items():
                classes[name] = classes.get(name, 0) + number
        ctx.out(f"efficacy: {len(found)} tables, {sum(c['cells'] for c in found.values())} "
                f"cells; {sum(c['equal'] for c in found.values())} equal the CSR; classified "
                "differences: " + (", ".join(f"{number} {name}" for name, number
                                             in sorted(classes.items())) or "none"))
        return passed
    return check


_efficacy = _efficacy_of(EFFICACY_GRIDS)
_efficacy_5b = _efficacy_of(REAL5B_GRIDS)


# real-4 (ADR-044): the 16 descriptive tables of the CSR (delivery D1), by CSR table: the
# part of real-4 that builds it and the first and last page it stands on. The gate takes
# each table's output from kit.yaml, the output whose reference names the table, so a
# part names its outputs itself. The counts of each table (its cells, and those the CSR
# prints) are pinned once its part is merged (PLAN.md section 2: R8); a table without
# them fails the gate.
REAL4_TABLES: dict[str, tuple[str, int, int]] = {
    "14-1.01": ("real-4a", 43, 43), "14-1.02": ("real-4a", 44, 44),
    "14-1.03": ("real-4a", 45, 45), "14-2.01": ("real-4a", 46, 48),
    "14-4.01": ("real-4a", 62, 62),
    "14-5.01": ("real-4b", 63, 78), "14-5.02": ("real-4b", 79, 79),
    "14-7.04": ("real-4b", 149, 150),
    "14-3.10": ("real-4c", 58, 58), "14-7.01": ("real-4c", 139, 143),
    "14-7.02": ("real-4c", 144, 147), "14-7.03": ("real-4c", 148, 148),
    "14-6.01": ("real-4d", 80, 94), "14-6.02": ("real-4d", 95, 96),
    "14-6.03": ("real-4d", 97, 98), "14-6.04": ("real-4d", 99, 131),
}
# CSR table -> (cells, printed), from `specfirst check cdiscpilot01`: real-4a's and
# real-4b's tables on the merge of main 5da260d, real-4c's on its merge (54eeb22),
# real-4d's on its merge (ccdf64d).
REAL4_COUNTS: dict[str, tuple[int, int]] = {
    "14-1.01": (24, 24), "14-1.02": (70, 59), "14-1.03": (228, 220),
    "14-2.01": (295, 248), "14-4.01": (78, 78),
    "14-5.01": (1275, 1178), "14-5.02": (25, 22), "14-7.04": (138, 138),
    "14-3.10": (286, 252), "14-7.01": (826, 513),
    "14-7.02": (637, 351), "14-7.03": (154, 96),
    "14-6.01": (3249, 2880), "14-6.02": (310, 302),
    "14-6.03": (310, 303), "14-6.04": (5418, 3615),
}


def real4_outputs(kit) -> tuple[dict[str, list[str]], list[str]]:
    """The outputs of kit.yaml whose CSR reference names a table of real-4, by table, and
    the tables no output names."""
    by_table: dict[str, list[str]] = {}
    for display in kit.displays().values():
        if display.reference is not None and display.reference.table in REAL4_TABLES:
            by_table.setdefault(display.reference.table, []).append(display.output)
    return by_table, sorted(set(REAL4_TABLES) - set(by_table))


def _descriptive(ctx: Context) -> bool:
    """Each of the 16 tables is one output of the kit with its CSR reference; every printed
    cell equals the CSR or has exactly one class with a proof that holds, with no problem;
    its counts are those the gate pins. And the sign-offs of the kit's reference records and
    their append-only change log hold, as `specfirst check` holds them (the final review of
    real-4, R2)."""
    from specfirst import kit as kits
    from specfirst.machine import build, references

    by_table, missing = real4_outputs(kits.load_kit(ctx.root, PILOT))
    twice = sorted(table for table, outputs in by_table.items() if len(outputs) > 1)
    if missing or twice:
        ctx.out(f"descriptive: {16 - len(missing)} of the 16 tables have an output in kit.yaml"
                + (f"; none for {', '.join(missing)}" if missing else "")
                + (f"; more than one for {', '.join(twice)}" if twice else ""))
        return False
    output_of = {outputs[0]: table for table, outputs in by_table.items()}
    passed, counts = build.display_checks(ctx.root, PILOT, _first_build(ctx), ctx.out)
    found = {count["output"]: count for count in counts if count["output"] in output_of}
    classes: dict[str, int] = {}
    for output, table in sorted(output_of.items(), key=lambda item: item[1]):
        count = found.get(output)
        pinned = REAL4_COUNTS.get(table)
        if count is None or count.get("reference") != "csr" or count["problems"] or (
                count["equal"] + count["classified"] != count["cells"]) or pinned is None or (
                count["cells"], count["printed"]) != pinned:
            ctx.out(f"descriptive: {output} (CSR Table {table}): {count}. The gate asks for "
                    + (f"{pinned[0]} cells, {pinned[1]} of them printed" if pinned else
                       "the counts pinned at integration (none yet)")
                    + ", each equal or with one classified difference, and no problem")
            passed = False
            continue
        for name, number in count["classes"].items():
            classes[name] = classes.get(name, 0) + number
    ctx.out(f"descriptive: {len(found)} tables built against the CSR; classified "
            "differences: " + (", ".join(f"{number} {name}" for name, number
                                         in sorted(classes.items())) or "none"))
    return references.checks(ctx.root, PILOT, ctx.out) and passed


def _e22_hint(ctx: Context) -> bool:
    """Evidence E22: the LS means of Table 14-3.11 are averages over the weeks.

    Gold takes them at Week 24, as the SAP says (custom:eff-mmrm-visit). The hint
    holds when no printed number of the table follows from Week 24 and every one
    follows from the average: each of its differing cells has an other_build
    proof that holds and names the averaged analyses.
    """
    from specfirst.machine import build, csr

    passed, counts = build.display_checks(ctx.root, PILOT, _first_build(ctx), lambda line: None)
    count = next((c for c in counts if c["output"] == "Out14-3-11"), None)
    entries = csr.load_exceptions(ctx.root / "kits" / PILOT / "gold" / "exceptions.yaml").get(
        "Out14-3-11", [])
    averaged = [entry for entry in entries if entry["proof"].get("kind") == "other_build"
                and all(str(other).endswith("_Avg")
                        for other in (entry["proof"].get("analyses") or {"": ""}).values())]
    if count is None:
        ctx.out("E22: Table 14-3.11 is not built")
        return False
    body = count["printed"] - 3  # the three counts of the header are no model result
    # Cells the CSR leaves empty are empty in the grid too: they count as equal.
    equal = count["equal"] - (count["cells"] - count["printed"]) - 3
    ctx.out(f"E22: Table 14-3.11 prints {body} numbers of the model; at Week 24 {equal} of "
            f"them equal the CSR; averaged over weeks 8, 16 and 24, {len(averaged)} cells give "
            f"the CSR's text (other_build proofs that hold: {count['classified']} of "
            f"{count['cells'] - count['equal']} differing cells)")
    holds = passed and equal == 0 and len(averaged) == body and count["classified"] == body
    ctx.out("E22: the LS means of Table 14-3.11 are averages over the weeks: "
            + ("the hint holds" if holds else "not shown"))
    return holds


def _cmh_engines_of(asked: dict[str, tuple[int, int]]) -> Callable[[Context], bool]:
    """Rule R11 for the CMH test: the R engine's results are the Python engine's. `asked`:
    per result set the number of results, and of those with a value; the others have none
    in either engine (a parameter with one category on treatment, real-5)."""
    def check(ctx: Context) -> bool:
        from specfirst.machine.canonical import read_jsonl

        folder = _first_build(ctx) / "gold" / "ard"
        number = empty = 0
        worst = 0.0
        problems = []
        for name, (results, valued) in asked.items():
            found: dict[str, dict[str, object]] = {}
            for engine, suffix in (("Python", ""), ("R", ".r")):
                path = folder / f"{name}{suffix}.jsonl"
                if not path.is_file():
                    ctx.out(f"CMH: no ARD of the {engine} engine at {path}")
                    return False
                found[engine] = {row["id"]: row["raw_value"] for row in read_jsonl(path)
                                 if row["method_id"] == "test.cmh"}
            python, r = found["Python"], found["R"]
            without = {key for key in set(python) & set(r) if python[key] is None is r[key]}
            if set(python) != set(r) or (len(python), len(python) - len(without)) != (
                    results, valued):
                problems.append(f"{name}: the engines give {len(python)} and {len(r)} results, "
                                f"{len(without)} of them without a value in either; the gate "
                                f"asks for the same {results}, {valued} of them with a value")
            for key in sorted((set(python) & set(r)) - without):
                a, b = python[key], r[key]
                if not isinstance(a, float) or not isinstance(b, float):
                    problems.append(f"{key}: {a!r} and {b!r}")
                    continue
                worst = max(worst, abs(a - b) / max(abs(a), abs(b)))
                ctx.out(f"CMH: {key}: Python {a!r}, R {b!r}")
            number, empty = number + len(python), empty + len(without)
        if worst > 1e-9:
            problems.append(f"the largest relative difference is {worst:.1e} (allowed 1e-09)")
        ctx.out(f"CMH: {number} results in both engines, {empty} of them without a value in "
                f"either; largest relative difference {worst:.1e} (allowed 1e-09)"
                + "".join(f"; {p}" for p in problems))
        return not problems
    return check


# real-5b: the three p-values of Table 14-3.13, one per week.
_cmh_engines = _cmh_engines_of({"efficacy-cibic": (3, 3)})


def _decisions(ctx: Context) -> bool:
    from specfirst.machine import build

    return build.decision_checks(ctx.root, PILOT, _first_build(ctx), ctx.out)


def _method_vectors_5a(ctx: Context) -> bool:
    return _pytest(ctx, "tests/methods", "methods.xml", REAL5A_METHOD_TESTS)


def _defects_5a(ctx: Context) -> bool:
    return _pytest(ctx, "tests/defects", "defects.xml", REAL5A_DEFECTS)


REPRODUCTION_KIT = "pharmaverse-generic"
# real-6 (ADR-042): the defects planted in the reproduction kit's records, exceptions and
# data, each of which `specfirst reproduce` must name (tests/reproduce).
REPRODUCE_DEFECTS = ("P1-value", "P2-cell", "P3-entry", "P4-wide", "P5-quote", "P6-anchor",
                     "P7-unanswered", "P8-relabel", "P9-input", "P10-ours", "P11-copies",
                     "P12-equal", "P13-eot")
# With the test that our values are those the comments of the exceptions state.
REPRODUCE_TESTS = (*REPRODUCE_DEFECTS, "ours-stated")


def _kit_assembles(kit_id: str) -> Callable[[Context], bool]:
    def check(ctx: Context) -> bool:
        """The reproduction kit assembles from the cache at its pinned hashes; git holds
        none of its data or programs."""
        from specfirst import kit

        names = asciicheck.maintained_files(ctx.root)
        problems = kit.tracked_data_problems(ctx.root, names)
        for problem in problems:
            ctx.out(f"data in git: {problem}")
        ctx.out(f"data in git (E20): {len(names)} maintained files checked, "
                f"{len(problems)} problems")
        return kit.run_assemble(ctx.root, kit_id, ctx.out) == 0 and not problems

    return check


def _reproduces(kit_id: str) -> Callable[[Context], bool]:
    def check(ctx: Context) -> bool:
        from specfirst import reproduce

        code = reproduce.run(ctx.root, kit_id, ctx.out)
        report = reproduce.work_dir(ctx.root, kit_id) / "report.json"
        if code == 0 and report.is_file():
            ctx.made[f"reproduce {kit_id}"] = report.read_text(encoding="ascii")
        return code == 0

    return check


def _reproduces_again(kit_id: str) -> Callable[[Context], bool]:
    def check(ctx: Context) -> bool:
        """A second run, from a fresh read of every data file, writes the same report."""
        from specfirst import reproduce

        first = ctx.made.get(f"reproduce {kit_id}")
        if first is None:
            ctx.out("no report of the first run to compare with")
            return False
        code = reproduce.run(ctx.root, kit_id, lambda line: None)
        second = (reproduce.work_dir(ctx.root, kit_id) / "report.json").read_text(
            encoding="ascii")
        same = second == first
        ctx.out(f"report.json of the second run: {len(second)} bytes, "
                f"{'the same as' if same else 'NOT the same as'} the first")
        return code == 0 and same

    return check


_reproduction_kit = _kit_assembles(REPRODUCTION_KIT)
_reproduce = _reproduces(REPRODUCTION_KIT)
_reproduce_again = _reproduces_again(REPRODUCTION_KIT)


def _reproduce_defects(ctx: Context) -> bool:
    return _pytest(ctx, "tests/reproduce", "reproduce.xml", REPRODUCE_TESTS)


PHMPT_KIT = "mrna-1273-p201-d57"
# phmpt-1 (ADR-047): the defects planted in the kit of the PHMPT release, each of which
# `specfirst reproduce` must name (tests/phmpt); with `ours-stated`, as real-6's.
PHMPT_DEFECTS = ("H1-value", "H2-cell", "H3-entry", "H4-quote", "H5-anchor", "H6-pin",
                 "H7-condition", "H8-mask", "H9-column")
PHMPT_TESTS = (*PHMPT_DEFECTS, "ours-stated")


def _phmpt_defects(ctx: Context) -> bool:
    return _pytest(ctx, "tests/phmpt", "phmpt.xml", PHMPT_TESTS)


def _defects_5b(ctx: Context) -> bool:
    return _pytest(ctx, "tests/defects", "defects.xml", REAL5B_DEFECTS)


# real-5 (ADR-012, ADR-015 and its amendment of real-5, ADR-053): the 14 model-based tables
# of the CSR (delivery D2): the five of real-5a and real-5b, and the nine of csr-real-5c and
# csr-real-5d. Each: its result set, its CSR table, its cells and the cells the CSR prints.
REAL5_GRIDS = {**EFFICACY_GRIDS, **REAL5B_GRIDS,
               "Out14-3-02": ("csr-real-5c", "14-3.02", 33, 22),
               "Out14-3-04": ("csr-real-5c", "14-3.04", 33, 22),
               "Out14-3-06": ("csr-real-5c", "14-3.06", 33, 22),
               "Out14-3-07": ("csr-real-5c", "14-3.07", 51, 40),
               "Out14-3-08": ("csr-real-5c", "14-3.08", 51, 40),
               "Out14-3-09": ("csr-real-5c", "14-3.09", 51, 40),
               "Out14-3-12": ("csr-real-5c", "14-3.12", 42, 31),
               "Out14-6-05": ("csr-real-5d", "14-6.05", 714, 440),
               "Out14-6-06": ("csr-real-5d", "14-6.06", 49, 41)}
# The CMH tests of Tables 14-3.13, 14-6.05 and 14-6.06 (rule R11), those of the two proofs
# with them: per result set the results, and those with a value.
REAL5_CMH = {"efficacy-cibic": (3, 3), "csr-real-5d": (52, 23)}
# The test that holds every cell of a table, by its whole name: other tests have the table's ID
# as their parameter too (the review of real-5, H2).
_CELLS = "test_every_cell_equals_the_csr_or_has_its_entry[{}]"
# The tests of the tables and of their proofs, with their planted defects, run strictly: each
# file and the tests that must have run, a test by its name, with its parameters or without, or
# by the parameters alone.
REAL5_TESTS: dict[str, tuple[str, ...]] = {
    "tests/unit/test_real5_5c.py": (
        *(_CELLS.format(f"Out14-3-{table}") for table in ("02", "04", "06", "07", "08", "09",
                                                          "12")),
        "values carried forward among the completers",
        "every efficacy subject for the completers", "the women under the table of the men",
        "Week 16 for Week 24", "the site left out of the model", "the mean ADQSNPIX brings",
        "an entry dropped", "test_the_event_and_its_layouts_fit",
        "test_the_records_fit_and_bind_every_element", "test_every_quote_stands_in_its_document",
        "test_the_event_fits_the_ars_schema", "test_the_seven_baseline_cells_fall_together",
        "test_a_document_states_every_note_but_one"),
    "tests/unit/test_real5_5d.py": (
        _CELLS.format("Out14-6-05"), _CELLS.format("Out14-6-06"), "no stratum for chemistry",
        "hematology at the last visit only", "no stratum for Hy's Law",
        "Hy's Law among those high at baseline, for normal",
        "test_the_event_and_its_layouts_fit", "test_the_records_fit_and_bind_every_element",
        "test_every_quote_stands_in_its_document",
        # The eight defects the review of real-5 planted and no test saw (F3).
        "another statistic of the CMH test", "another statistic for hematology",
        "no stratum in Table 14-6.06", "chemistry to Week 26", "hematology to Week 26",
        "a key the schema does not know", "a quote of the SAP changed", "a column unbound",
        "Out14-6-05-an entry dropped", "Out14-6-06-an entry dropped",
        "Out14-6-05-no entry left", "Out14-6-06-no entry left",
        # Gold cut or mixed with the kit's own entries (its second pass, G1 and G5).
        "the other side's denominators", "a condition in a group",
        "a condition in the analysis set", "test_a_cell_the_record_explains_has_golds_text",
        "test_the_record_of_a_pair_is_the_kits_and_says_golds_side"),
    "tests/unit/test_csr_other_records.py": (
        "test_the_cells_of_the_other_records_are_classified",
        "test_a_cell_that_still_differs_fails_every_entry_of_the_pair",
        "test_a_twin_differs_in_its_records_alone", "test_other_conditions_of_a_side_fail",
        "test_a_table_that_shows_the_other_side_fails_without_an_entry",
        "test_an_analysis_on_golds_dataset_with_another_subset_fails",
        "test_an_analysis_on_the_other_dataset_fails_whatever_it_reads",
        "test_an_entry_names_golds_text", "test_two_clauses_never_have_the_same_words"),
    "tests/unit/test_csr_texts_absent.py": (
        "test_a_note_no_document_states_is_classified", "test_the_bound_is_five_words_in_a_row",
        "test_one_sentence_of_a_note", "test_a_proof_that_does_not_hold_is_a_problem"),
    "tests/unit/test_csr_texts_quoted.py": (
        "test_a_title_that_shortens_a_word_of_ours_is_quoted", "test_another_title_is_not_quoted",
        "test_a_title_with_another_sign_is_not_quoted"),
    "tests/unit/test_real5_adam.py": (
        "test_adnpimn_is_the_mean_of_the_flagged_scores_of_weeks_4_to_24",
        "test_adnpimn_with_a_planted_defect"),
    "tests/unit/test_real5_adam_lab.py": (
        "test_adlbcw_is_the_worst_category_of_weeks_2_to_24",
        "test_adlbcw_with_a_planted_defect", "test_adlbhyw_with_a_planted_defect",
        "test_adlbhyw_is_the_worst_status_and_two_baselines",
        "test_no_parameter_of_the_table_has_both_categories")}


def _ran(test_id: str, name: str) -> bool:
    """Whether the test a report names `name` is the required one: by its whole name, by the
    test's own name whatever its parameters, or by the parameters alone."""
    return test_id in (name, name.partition("[")[0]) or name.endswith(f"[{test_id}]")


# D16, D17 and D18 read every table of the kit with a CSR page, every sign-off and every
# record, so they hold the nine tables of real-5 too; the defects planted in their event,
# records, entries and proofs are in REAL5_TESTS.
REAL5_DEFECTS = (*REAL5B_DEFECTS, "D15-texts", "D16-completeness", "D17-references",
                 "D18-unconfirmed")
# The cells that differ from the CSR, by the proof of their entry, and the texts with a class
# (the review of real-5, F2): 82 cells and 4 texts, as the report's section "For N2" has them.
# Fewer is no better: gold would have taken a rule of the CSR that no document states.
_LIMITS = {"other_pattern": 3}  # the decimals of the confidence limits
REAL5_DIFFERENCES: dict[str, tuple[dict[str, int], int]] = {
    **{output: (_LIMITS, 0) for output in (
        "Out14-3-01", "Out14-3-02", "Out14-3-03", "Out14-3-04", "Out14-3-05", "Out14-3-06",
        "Out14-3-08", "Out14-3-09")},
    "Out14-3-07": (_LIMITS, 2),
    "Out14-3-11": ({"other_build": 12}, 0),
    "Out14-3-12": ({"other_pattern": 3, "other_records": 7}, 0),
    "Out14-3-13": ({"other_pattern": 3, "other_build": 21}, 1),
    "Out14-6-05": ({"other_records": 3}, 0),
    "Out14-6-06": ({"other_records": 6}, 1)}
_model_grids = _efficacy_of(REAL5_GRIDS, REAL5_DIFFERENCES)


def _model_based(ctx: Context) -> bool:
    """Every printed cell of the 14 tables equals the CSR or has exactly one class with a
    proof that holds, and their texts are held under the kit's catalogue of accepted
    differences (`_efficacy_of`); and the sign-offs of the kit's reference records and their
    append-only change log hold, as `specfirst check` holds them."""
    from specfirst.machine import references

    passed = _model_grids(ctx)
    return references.checks(ctx.root, PILOT, ctx.out) and passed


def _defects_5(ctx: Context) -> bool:
    return _pytest(ctx, "tests/defects", "defects.xml", REAL5_DEFECTS)


def _table_tests_5(ctx: Context) -> bool:
    return all([_pytest(ctx, path, f"{Path(path).stem}.xml", required)
                for path, required in REAL5_TESTS.items()])


# Issue #43 (ADR-032): the whole delivered output is compared. For each output with a CSR
# reference: its texts (titles, column labels, the population line, footnotes), how many
# of them are the CSR's without their blanks, how many the catalogue of accepted
# differences accepts and by which entries, and how many differ with one class and a
# proof; and the words of its CSR page, each in exactly one field of the parsed grid.
TEXTS = {
    "Out14-3-01": (9, 5, {"same_analysis_set": 1, "footnote_reworded": 3}, 0, 196),
    "Out14-3-03": (9, 5, {"same_analysis_set": 1, "footnote_reworded": 3}, 0, 194),
    "Out14-3-05": (9, 5, {"same_analysis_set": 1, "footnote_reworded": 3}, 0, 194),
    "Out14-3-11": (7, 5, {"same_analysis_set": 1, "footnote_reworded": 1}, 0, 128),
    "Out14-3-13": (8, 6, {"same_analysis_set": 1}, 1, 260),
}
ISSUE43_DEFECTS = ("D9-efficacy", "D11-efficacy-5b", "D15-texts", "D16-completeness",
                   "D18-unconfirmed")
# Issue #39, items 1, 2 and 4 (ADR-032): a record per reference output, the sign-offs.
ISSUE39_DEFECTS = ("D17-references", "D18-unconfirmed")


def _accepted(ctx: Context) -> bool:
    """The catalogue of accepted text differences the pilot names: it loads, every entry
    has its rule in the code and every rule its entry, and its version is frozen."""
    from specfirst import kit as kits
    from specfirst.compile import versions
    from specfirst.machine import accepted

    try:
        label = kits.load_kit(ctx.root, PILOT).accepted
        if label is None:
            ctx.out(f"catalogue: {PILOT} names no catalogue of accepted differences "
                    "(`standard.accepted`)")
            return False
        catalogue = accepted.load(ctx.root, label)
    except (kits.KitError, accepted.AcceptedError, OSError) as error:
        ctx.out(f"catalogue: {error}")
        return False
    version = versions.load(ctx.root).get(label)
    frozen = version is not None and version.status == "frozen"
    ctx.out(f"catalogue: {label} ({'frozen' if frozen else 'not frozen'}): "
            f"{len(catalogue.entries)} entries, each with its rule ("
            + ", ".join(f"{entry.id} for {'/'.join(entry.kinds)}"
                        for entry in catalogue.entries)
            + f"); {len(catalogue.sets)} analysis sets and {len(catalogue.methods)} methods "
            "in its vocabularies")
    return frozen


def _texts(ctx: Context) -> bool:
    """Every text of the outputs with a CSR reference is the CSR's, differs from it by
    entries of the catalogue only, or has exactly one class with a proof that holds."""
    from specfirst.machine import build

    passed, counts = build.display_checks(ctx.root, PILOT, _first_build(ctx),
                                          lambda line: None)
    # The outputs of TEXTS only: the parts of real-4 add others (ADR-044, its amendment
    # after refcheck), which the gate real-4 holds.
    found = {count["output"]: count for count in counts
             if count.get("reference") == "csr" and count["output"] in TEXTS}
    if set(found) != set(TEXTS):
        ctx.out(f"texts: the kit compares {sorted(found)} of the outputs the gate asks for, "
                f"{sorted(TEXTS)}, with the CSR")
        return False
    entries: dict[str, int] = {}
    for output, count in sorted(found.items()):
        texts = count["texts"]
        number, identical, accepted_by, classified, _ = TEXTS[output]
        got = (texts["identical"] + texts["accepted"] + texts["differs"], texts["identical"],
               texts["entries"], texts["classified"])
        ctx.out(f"texts: {output}: {got[0]} texts, {got[1]} identical, {texts['accepted']} "
                "accepted (" + (", ".join(f"{name} {n}" for name, n in texts["entries"].items())
                                or "none")
                + f"), {texts['differs']} differ, {got[3]} of them with one class and a proof")
        if got != (number, identical, accepted_by, classified) or texts["differs"] != texts[
                "classified"] or count["problems"]:
            ctx.out(f"texts: {output}: the gate asks for {number} texts, {identical} "
                    f"identical, accepted {accepted_by}, {classified} classified and no "
                    f"other difference, and no problem ({count['problems']} problems)")
            passed = False
        for name, n in texts["entries"].items():
            entries[name] = entries.get(name, 0) + n
    ctx.out(f"texts: {len(found)} outputs, "
            f"{sum(TEXTS[output][0] for output in found)} texts; accepted by entry: "
            + (", ".join(f"{name} {n}" for name, n in sorted(entries.items())) or "none"))
    return passed


def _completeness(ctx: Context) -> bool:
    """The parsed grid of every CSR page is the whole page: every word of the page stands
    in exactly one field of the grid."""
    from specfirst import kit as kits
    from specfirst.machine import csrparse

    kit = kits.load_kit(ctx.root, PILOT)
    passed, seen = True, set()
    for spec in kit.results:
        for display in spec.displays:
            reference = display.reference
            if reference is None or display.output not in TEXTS:  # real-4 holds the others
                continue
            seen.add(display.output)
            try:
                text = csrparse.page_text(_first_build(ctx) / reference.file, reference.page)
                made = csrparse.parse(text, reference.table)
            except csrparse.CsrError as error:
                ctx.out(f"completeness: {display.output}: {error}")
                passed = False
                continue
            problems = csrparse.completeness(text, made)
            words = sum(len(line.split()) for line in text.splitlines())
            ctx.out(f"completeness: {display.output}: CSR Table {reference.table} (page "
                    f"{reference.page}): {words} words on the page, "
                    f"{sum(csrparse.grid_words(made).values())} in the fields of the parsed "
                    f"grid; {len(problems)} problems")
            for problem in problems:
                ctx.out(f"completeness: {display.output}: {problem}")
            if problems or words != TEXTS.get(display.output, (0, 0, {}, 0, -1))[4]:
                ctx.out(f"completeness: {display.output}: the gate asks for "
                        f"{TEXTS.get(display.output, (0, 0, {}, 0, 'no'))[4]} words, each in "
                        "exactly one field")
                passed = False
    if seen != set(TEXTS):
        ctx.out(f"completeness: the kit has the references {sorted(seen)}, the gate asks for "
                f"{sorted(TEXTS)}")
        passed = False
    return passed


def _defects_43(ctx: Context) -> bool:
    return _pytest(ctx, "tests/defects", "defects.xml", ISSUE43_DEFECTS)


def _references(ctx: Context) -> bool:
    """Every reference output has its record, the parse made now is the record's, every
    record is signed off at its present grid, and the sign-offs and the log of re-pins
    are append-only in git history."""
    from specfirst import kit as kits
    from specfirst.machine import csrparse, references

    kit = kits.load_kit(ctx.root, PILOT)
    passed = True
    for spec in kit.results:
        for display in spec.displays:
            reference = display.reference
            if reference is None or display.output not in TEXTS:  # real-4 holds the others
                continue
            try:
                table = csrparse.read_table(_first_build(ctx) / reference.file, reference.page,
                                            reference.table)
            except csrparse.CsrError as error:
                ctx.out(f"references: {display.output}: {error}")
                passed = False
                continue
            problems = references.problems(kit, display, table)
            ctx.out(f"references: {display.output}: grid "
                    f"{csrparse.grid_sha256(table)[:12]}, parser "
                    f"{csrparse.parser_sha256()[:12]}, poppler {csrparse.poppler_version()}, "
                    f"made by {reference.engine or 'an engine not on record'}"
                    + (f" (release {reference.release})" if reference.engine else "")
                    + f"; {len(problems)} problems")
            for problem in problems:
                ctx.out(f"references: {problem}")
            passed = passed and not problems
    # The sign-offs and the log of every record are checked; the records counted are those
    # of TEXTS.
    return references.checks(ctx.root, PILOT, ctx.out) and passed and len(
        [record for record in kit.references if record.output in TEXTS]) == len(TEXTS)


def _defects_39(ctx: Context) -> bool:
    return _pytest(ctx, "tests/defects", "defects.xml", ISSUE39_DEFECTS)


def _method_class(ctx: Context) -> bool:
    """The class method_not_in_registry and its proof on printed counts: its planted cases,
    and the count of the pilot's cells of that class (none today)."""
    from specfirst.machine import build, csr

    code = ctx.command([sys.executable, "-m", "pytest", "tests/unit/test_csr_method.py", "-q"])
    _, counts = build.display_checks(ctx.root, PILOT, _first_build(ctx), lambda line: None)
    cells = sum(count.get("classes", {}).get(csr.OTHER_METHOD, 0) for count in counts)
    ctx.out(f"method class: {cells} cells of the pilot are of the class {csr.OTHER_METHOD}, "
            "counted apart from the classes of section 4.8")
    return code == 0


# Issue #29 (ADR-021): one standalone recomputation script per analysis of the pilot's three
# reporting events, run sealed on the reference ADaM and compared with the gold ARD.
RECOMPUTE_ANALYSES = 69
RECOMPUTE_TESTS = ("RC1-unplanted", "RC2-weights", "RC3-quantiles", "RC4-cmh", "RC5-checks",
                   "RC6-comparison")


# Issue #32 (ADR-045): the survival methods, their vectors and the survival event of our own
# on the pilot's ADTTE (tests/survival).
ISSUE32_METHOD_TESTS = (*REAL5A_METHOD_TESTS, "survival")
SURVIVAL_TESTS = ("S1-engines", "S2-curves", "S3-ties", "S4-recompute", "S5-planted")


def _method_vectors_32(ctx: Context) -> bool:
    return _pytest(ctx, "tests/methods", "methods.xml", ISSUE32_METHOD_TESTS)


def _survival_pilot(ctx: Context) -> bool:
    return _pytest(ctx, "tests/survival", "survival.xml", SURVIVAL_TESTS)


def _recompute(ctx: Context) -> bool:
    """Every analysis is reproduced by its script, and every script passes the static check
    and runs sealed."""
    from specfirst.recompute import run as recompute

    result = recompute.recompute(ctx.root, PILOT, build=_first_build(ctx), out=ctx.out)
    counts = result.report.get("counts", {})
    if counts != {"reproduced": RECOMPUTE_ANALYSES}:
        ctx.out(f"recompute: {RECOMPUTE_ANALYSES} analyses must be reproduced; the report has "
                f"{counts}")
    return result.passed and counts == {"reproduced": RECOMPUTE_ANALYSES}


def _recompute_independence(ctx: Context) -> bool:
    """The checks that no part of the engine is called (ADR-021, decision 5): the static check
    of every script, the imports of the generator, the sealed runs. They hold the routes
    static.py and seal.py name, not every route (decision 5)."""
    import json

    from specfirst.recompute import generate, static

    checks = json.loads((generate.recompute_dir(ctx.root, PILOT) / "run" / "checks.json")
                        .read_text(encoding="ascii"))
    plan = json.loads((generate.recompute_dir(ctx.root, PILOT) / "bundle" / "plan.json")
                      .read_text(encoding="ascii"))
    languages = [e.get("language") for e in plan["analyses"] if "not_covered" not in e]
    bad = {name: problems for name, problems in checks["static"].items() if problems}
    ctx.out(f"static check: {len(checks['static']) - len(bad)} of {len(checks['static'])} "
            f"scripts ({languages.count('python')} Python, {languages.count('r')} R) import, "
            "name and call only what the allow-lists hold, call their reader only in the one "
            "form of a read of a dataset of their plan, and state only the ARS's numbers")
    for name, problems in sorted(bad.items()):
        ctx.out(f"  {name}: {'; '.join(problems[:3])}")
    generator = static.generator_problems(Path(static.__file__).resolve().parent)
    ctx.out(f"generator: src/specfirst/recompute imports {len(generator)} modules of the "
            "engine; its standalone files (seal.py, bundle/) import nothing of specfirst")
    for problem in generator:
        ctx.out(f"  {problem}")
    ctx.out(f"sealed runs: {len(languages) - len(checks['sealed'])} of {len(languages)} "
            "scripts ran in a fresh folder outside the checkout, on copies of the reference "
            "ADaM, the Python ones through seal.py, whose audit hook refuses specfirst, yamaa "
            "and every open of a file in the checkout or the build")
    for name, why in sorted(checks["sealed"].items()):
        ctx.out(f"  {name}: {why}")
    return not bad and not generator and not checks["sealed"]


def _recompute_export(ctx: Context) -> bool:
    """The bundle is deterministic, and a reviewer's run of it by its own run_all.sh, in a
    fresh folder, gives the same outputs byte for byte and the same report."""
    import json
    import shutil
    import tempfile

    from specfirst import kit as kits
    from specfirst.recompute import generate
    from specfirst.recompute import run as recompute

    base = generate.recompute_dir(ctx.root, PILOT)
    first = _first_build(ctx)
    kit = kits.load_kit(ctx.root, PILOT)
    with tempfile.TemporaryDirectory(prefix="specfirst-export-") as name:
        tmp = Path(name)
        commit, clean = recompute.head(ctx.root)
        generate.generate(ctx.root, PILOT, first, tmp / "again", commit, clean,
                          out=lambda _line: None)
        same = generate.bundle_hashes(tmp / "again") == generate.bundle_hashes(base / "bundle")
        ctx.out(f"export: the bundle generated again has the same bytes: {same}")
        dest = generate.export(base / "bundle", tmp / "reviewer")
        adam = tmp / "adam"
        shutil.copytree(first / kit.reference, adam)
        env = {**recompute.sealed_env(tmp), "PYTHON": sys.executable, "RSCRIPT": "Rscript"}
        started = time.monotonic()
        done = subprocess.run(["sh", "run_all.sh", str(adam), str(tmp / "work")], cwd=dest,
                              env=env, capture_output=True, text=True, timeout=7200)
        ctx.out(f"export: sh run_all.sh in a fresh copy of the bundle exited {done.returncode} "
                f"in {time.monotonic() - started:.0f} s; its last line: "
                f"{(done.stdout.strip().splitlines() or [''])[-1]}")
        if done.returncode != 0:
            ctx.out(done.stderr.strip()[-1000:])
        mine = sorted(p.relative_to(base / "run" / "out").as_posix()
                      for p in (base / "run" / "out").rglob("*.csv"))
        theirs = sorted(p.relative_to(tmp / "work" / "out").as_posix()
                        for p in (tmp / "work" / "out").rglob("*.csv")) \
            if (tmp / "work" / "out").is_dir() else []
        differ = [f for f in mine if f not in theirs or
                  (base / "run" / "out" / f).read_bytes() != (tmp / "work" / "out" / f)
                  .read_bytes()]
        ctx.out(f"export: {len(mine) - len(differ)} of {len(mine)} outputs of the reviewer's "
                "run have the bytes of the sealed run's")
        for f in differ[:10]:
            ctx.out(f"  differs: {f}")
        report = tmp / "work" / "report.json"
        same_report = report.is_file() and json.loads(report.read_text(encoding="ascii")) == \
            json.loads((base / "run" / "report.json").read_text(encoding="ascii"))
        ctx.out(f"export: the reviewer's report equals the sealed run's: {same_report}")
    return same and done.returncode == 0 and not differ and len(theirs) == len(mine) and \
        same_report


def _recompute_plants(ctx: Context) -> bool:
    return _pytest(ctx, "tests/recompute", "recompute.xml", RECOMPUTE_TESTS,
                   env={"SPECFIRST_RECOMPUTE_REUSE": "1"})


# Issue #31 (ADR-022): the review page of the pilot, on the outputs its acceptance names (the
# demographics and AE tables of CDISC's example), and the planted defects of the display, the
# trace and the page.
REVIEW_OUTPUTS = ("Out14-1-1", "Out14-3-1-1", "Out14-3-2-1")
REVIEW_DEFECTS = ("D7-display", "D8-trace", "D13-review", "D18-unconfirmed")


def _review(ctx: Context) -> bool:
    """The review page of the first build: it loads and runs nothing and draws every kind
    apart; every printed number of the outputs of the acceptance opens a panel that reaches
    SDTM and a citation or a house default; the sheet lists every decision; the second build
    of P1 gives the same page, byte for byte."""
    from specfirst.viewer import check, command, model, page

    target, review, text = command.write(ctx.root, PILOT, _first_build(ctx))
    problems = [*review.problems, *check.page_problems(text, review)]
    lines, found = check.acceptance(review, text, REVIEW_OUTPUTS)
    for line in lines:
        ctx.out(line)
    second = model.load(ctx.root, PILOT, _first_build(ctx).parent / "second")
    same = page.html(second) == text
    ctx.out(f"review: {target.relative_to(ctx.root)} has {len(text.encode('utf-8'))} bytes, "
            f"{len(review.analyses)} panels of analyses, {len(review.cells)} cells with a panel, "
            f"{len(review.sheet)} lines on the decision sheet; the second build of P1 gives the "
            f"same page: {same}")
    for problem in [*problems, *found][:20]:
        ctx.out(f"  {problem}")
    return not problems and not found and same


def _review_defects(ctx: Context) -> bool:
    return _pytest(ctx, "tests/defects", "defects.xml", REVIEW_DEFECTS)


# std-2a (PLAN.md section 13.4, ADR-025): the pilot's decision records over catalog@2, held by
# result; the defects planted in the records and the sockets of the kit, the socket of rows
# included (B10-rows; ADR-025, the amendment under ADR-051, step 2).
BYRESULT_DEFECTS = ("B1-value", "B2-catalog-gap", "B3-untaken", "B4-hiding", "B5-missing",
                    "B6-inert", "B7-outside", "B8-end-to-end", "B9-held", "B10-rows")
BYRESULT_SAME = ("problems", "counts", "decisions", "groups", "joint", "others",
                 "held_by_others")
# The pilot's counts by result over catalog@4 with the other values (catalog-4d, part 4d2;
# ADR-025, the amendment under ADR-051, step 2): 17 records covered by their probe, of them
# pop.adsl.subjects through the socket of rows, ae.teae.no_start covered by its other value,
# and none not covered.
BYRESULT_COUNTS = (("adam_covered", 18), ("adam_not_covered", 0))


def _by_result(ctx: Context) -> bool:
    """Every catalog record of the pilot whose fragment writes into ADaM leaves every cell of
    every ADaM dataset unchanged, group by group and all at once; every other value is
    swapped in too; the report is build/byresult/<kit>.json. A second check gives the same
    groups, probes, records, counts and other values (rule R4)."""
    import json

    from specfirst.machine import byresult

    path = byresult.default_path(ctx.root, PILOT)
    code = byresult.run(ctx.root, PILOT, others=True, out_file=path, out=ctx.out)
    if not path.is_file():
        return False
    first = json.loads(path.read_text(encoding="ascii"))
    again = byresult.check(ctx.root, PILOT, others=True, out=lambda line: None).as_dict()
    differ = [key for key in BYRESULT_SAME if first[key] != again[key]]
    ctx.out(f"by result: a second check gives the same {', '.join(BYRESULT_SAME)}: "
            f"{'yes' if not differ else 'no, ' + ', '.join(differ) + ' differ'}")
    counts = first["counts"]
    off = [f"{name} {counts.get(name, 0)}, not {want}" for name, want in BYRESULT_COUNTS
           if counts.get(name, 0) != want]
    ctx.out("by result: the counts " + ", ".join(f"{name} {want}" for name, want
                                                  in BYRESULT_COUNTS)
            + (": as pinned" if not off else ": no, " + "; ".join(off)))
    return code == 0 and not differ and not off


def _build_pilot(ctx: Context) -> bool:
    from specfirst.machine import build

    return build.build(ctx.root, PILOT, out=ctx.out, allow_proposed=_allowing(ctx, PILOT)) == 0


def _decisions_built(ctx: Context) -> bool:
    from specfirst.machine import build

    return build.decision_checks(ctx.root, PILOT, None, ctx.out)


def _byresult_defects(ctx: Context) -> bool:
    return _pytest(ctx, "tests/byresult", "byresult.xml", BYRESULT_DEFECTS)


# std-2b (PLAN.md section 13.4, ADR-026): `specfirst rebuild --diff` on compiled builds; the
# scripted edits of the pilot's own vector and of SEP01; the defects planted on SEP01.
REBUILD_STUDIES = (PILOT, "sep01")
REBUILD_DEFECTS = ("C1-edits", "C2-own-value", "C3-kit", "R1-skip", "R2-edge", "R3-stale",
                   "R4-cell", "R5-element", "R6-output")


def _rebuild(ctx: Context) -> bool:
    """Every scripted edit of each study: the rebuild is the full build of the edited
    vector, byte for byte, and every change it shows was predicted. The diffs are written
    to build/rebuild/<study>/<edit>.json."""
    from specfirst.edit import rebuild

    codes = [rebuild.main(ctx.root, name, ["all"], None, None, True, True, None, out=ctx.out,
                          allow_proposed=_allowing(ctx, name))
             for name in REBUILD_STUDIES]
    return all(code == 0 for code in codes)


def _rebuild_again(ctx: Context) -> bool:
    """P1 of the diff (rule R4): with a new machine, every diff is the same bytes. The
    SHA-256 of each is printed, so that the diffs of two runs (another process, another
    hash seed, a clean clone) can be compared from their logs."""
    import hashlib

    from specfirst.edit import rebuild

    same = True
    for name in REBUILD_STUDIES:
        folder = rebuild.default_folder(ctx.root, name)
        made = rebuild.study(ctx.root, name)
        old = rebuild.old_build(made)
        for edit in made.edits:
            path = folder / f"{edit.name}.json"
            again = rebuild.dumps(rebuild.run_edit(made, old, edit.name, {edit.key: edit.value},
                                                   full=True))
            equal = path.is_file() and path.read_text(encoding="ascii") == again
            digest = hashlib.sha256(again.encode("ascii")).hexdigest()
            ctx.out(f"P1 {name} {edit.name}: {'the same bytes' if equal else 'DIFFERENT'}, "
                    f"sha256 {digest}")
            same = same and equal
    return same


def _rebuild_defects(ctx: Context) -> bool:
    return _pytest(ctx, "tests/rebuild", "rebuild.xml", REBUILD_DEFECTS)


# std-3 (PLAN.md section 13.4; ADR-028; issue #45): the edit loop. The demo script on the
# pilot; its three scripted edits by decision; the random edits held to full builds; the
# defects planted for the reading of "equal", the log, the custom flag and the page.
EDIT_DEMO = "scripts/edit_demo.sh"
EDIT_THREE = (("ae.teae.end", "mod-ae-emergence"), ("demo.age.groups", "mod-demographics"),
              ("tfl.columns.total", "tfl-ae-summary"))
EDIT_RANDOM = ((PILOT, 8), ("sep01", 12))
EDIT_DEFECTS = ("E1-pilot", "E2-wide", "E3-missing", "E4-strict", "E5-random", "L1-loop",
                "L2-line", "L3-last", "L4-removed", "L5-diff", "L6-old", "L7-unflagged",
                "L8-no-statement", "L9-page", "L10-missed", "L11-again", "L12-folder")


def _edit_demo_run(ctx: Context, number: int) -> tuple[int, Path]:
    """The demo script in a new folder of the gate's own."""
    import shutil

    folder = ctx.log_dir / f"demo-{number}"
    shutil.rmtree(folder, ignore_errors=True)
    path = f"{Path(sys.executable).parent}{os.pathsep}{os.environ.get('PATH', '')}"
    return ctx.command(["bash", EDIT_DEMO, str(folder)], env={"PATH": path}), folder


def _edit_demo(ctx: Context) -> bool:
    """The gate text of std-3, on the folder the demo script writes. For the three scripted
    edits every observed change is predicted, the observed diff being the full build of
    the edited vector, which the rebuild equals byte for byte; the surplus (predicted,
    unchanged) is printed by output and fails nothing (ADR-028, decision 1). The edit with
    no catalog alternative is flagged as custom, keeps its hand-written fragment (section
    7.6, step 2) and files a proposal. The log is written,
    and the folder has no problem (`loop.folder_problems`: the log, the records, the
    page)."""
    import json

    from specfirst.edit import loop, rebuild

    code, folder = _edit_demo_run(ctx, 1)
    if code != 0:
        ctx.out(f"{EDIT_DEMO}: exit {code}")
        return False
    problems = loop.folder_problems(ctx.root, PILOT, folder)
    entries = loop.read_log(folder)
    ctx.out(f"the log: {len(entries)} lines, {folder / loop.LOG}")
    scripted = entries[:len(EDIT_THREE)]
    if [(e.get("id"), e.get("unit")) for e in scripted] != list(EDIT_THREE):
        problems.append("the first three lines of the log are not the three scripted edits")
    for entry in scripted:
        made = json.loads((folder / entry["diff"]).read_text(encoding="ascii"))
        cells = made["surplus"]["cells"]
        ctx.out(f"edit {entry['n']} {entry['id']}: observed by the "
                f"{'full build' if made.get('referee') == 'full' else 'rebuild'}; "
                f"{cells['caught']} of {cells['changed']} changed cells predicted"
                f"{rebuild.places_text(rebuild.place_counts(made))}; "
                f"{cells['surplus']} of {cells['predicted']} predicted cells unchanged; "
                f"equal (the strict reading): {'yes' if rebuild.equal(made) else 'no'}")
        for line in rebuild.surplus_lines(made)[3:]:
            ctx.out(line)
        if made.get("referee") != "full" or made.get("full") != []:
            problems.append(f"edit {entry['n']}: not held to a full build that it equals")
        problems += [f"edit {entry['n']}: {problem}" for problem in rebuild.problems(made)]
    customs = [e for e in entries[len(EDIT_THREE):] if e.get("kind") == "custom"]
    if len(customs) != 1 or len(entries) != len(EDIT_THREE) + 1:
        problems.append("the log does not end with the one custom edit of the demo")
    for entry in customs:
        ctx.out(f"edit {entry['n']} {entry['id']}: flagged as custom ({entry['why']}); "
                f"proposal {entry['proposal']}; fragment {entry.get('fragment', 'none')}")
        if "fragment" not in entry:
            problems.append("the custom edit of the demo does not keep its fragment")
    for problem in problems:
        ctx.out(f"problem: {problem}")
    return not problems


def _edit_demo_again(ctx: Context) -> bool:
    """P1 of the loop (rule R4): the demo again, by other processes, in another folder:
    the log, the records, the diffs, the views, the proposal and the page are the same
    bytes. The SHA-256 of each file is printed, so that two runs can be compared."""
    import hashlib

    first = ctx.log_dir / "demo-1"
    code, second = _edit_demo_run(ctx, 2)
    if code != 0 or not first.is_dir():
        ctx.out(f"{EDIT_DEMO}: exit {code}")
        return False
    names = sorted({path.relative_to(folder).as_posix() for folder in (first, second)
                    for path in folder.rglob("*") if path.is_file()})
    same = bool(names)
    for name in names:
        one, two = first / name, second / name
        equal = one.is_file() and two.is_file() and one.read_bytes() == two.read_bytes()
        digest = hashlib.sha256(two.read_bytes()).hexdigest() if two.is_file() else "-"
        ctx.out(f"P1 {name}: {'the same bytes' if equal else 'DIFFERENT'}, sha256 {digest}")
        same = same and equal
    return same


def _edit_random(ctx: Context) -> bool:
    """Issue #45, item 4: a seeded sample of random edits of one to three decisions, each
    rebuilt from what the graph reaches and held to the full build of its vector."""
    from specfirst.edit import rebuild

    codes = [rebuild.main(ctx.root, name, None, None, None, False, True, None, out=ctx.out,
                          random_edits=count, allow_proposed=_allowing(ctx, name))
             for name, count in EDIT_RANDOM]
    return all(code == 0 for code in codes)


def _edit_defects(ctx: Context) -> bool:
    return _pytest(ctx, "tests/edit", "edit.xml", EDIT_DEFECTS)


# std-2d (PLAN.md section 13.4; ADR-025, decision 1; ADR-027): the identifiability matrix of
# the pilot's own vector on the frozen version 3; from catalog-4d (part 4d2) on version 4, with
# the pilot's rule of which subjects ADSL holds, which by result sets aside (A1-adsl).
SEPARATION_DEFECTS = ("C1-sep01", "S1-rebuild", "S2-record", "S3-reach", "A1-adsl")


OWN_MATRIX = "own-matrix"


def _own_matrix_path(root: Path) -> Path:
    return build_dir(root) / "separation" / f"{PILOT}-own.json"


def _own_matrix(ctx: Context) -> bool:
    """The matrix of the pilot's own vector, every other value rebuilt from the gold build:
    no problem in it, and the pilot's records carry its classes (`separation`,
    `identifiable`). Written to build/separation/cdiscpilot01-own.json; its SHA-256 is
    printed, so that two runs (a clean clone) can be compared from their logs."""
    import hashlib

    from specfirst.gen import separate

    try:
        made = separate.own_matrix(ctx.root)
    except separate.SeparationError as error:
        ctx.out(f"cannot make the matrix: {error}")
        return False
    for line in separate.lines(made):
        ctx.out(line)
    path = _own_matrix_path(ctx.root)
    separate.write(made, path)
    text = path.read_text(encoding="ascii")
    ctx.made[OWN_MATRIX] = text
    ctx.out(f"matrix written to {path.relative_to(ctx.root).as_posix()}, sha256 "
            f"{hashlib.sha256(text.encode('ascii')).hexdigest()}")
    found = separate.record_problems(ctx.root, made)
    for line in found:
        ctx.out(f"record: {line}")
    ctx.out(f"the pilot's records against the matrix: {len(found)} problems")
    return not made["problems"] and not found


def _own_matrix_full(ctx: Context) -> bool:
    """The matrix is reproducible: made again with a new machine and every other value
    built in full, it is the same bytes as the rebuilt matrix the check "matrix" made in
    this run, never a file an earlier run left (std-2d review, F8)."""
    import hashlib
    import json

    from specfirst.gen import separate
    from specfirst.machine import separation

    path = _own_matrix_path(ctx.root)
    written = ctx.made.get(OWN_MATRIX)
    if written is None:
        ctx.out("no matrix to compare with: the check 'matrix' made none in this run")
        return False
    try:
        made = separate.own_matrix(ctx.root, rebuilt=False)
    except separate.SeparationError as error:
        ctx.out(f"cannot make the matrix: {error}")
        return False
    text = separate.dumps(made)
    full = path.with_name(f"{PILOT}-own-full.json")
    full.write_text(text, encoding="ascii", newline="\n")
    for line in separation.differences(json.loads(written), made):
        ctx.out(f"differs: {line}")
    same = text == written
    ctx.out(f"every value built in full: {made['summary']['builds']} builds, sha256 "
            f"{hashlib.sha256(text.encode('ascii')).hexdigest()}; "
            f"{'the same bytes as the rebuilt matrix' if same else 'NOT the same bytes'}")
    return same


def _separation_defects(ctx: Context) -> bool:
    return _pytest(ctx, "tests/separation", "separation.xml", SEPARATION_DEFECTS)


# real-3 (PLAN.md section 13.3): the five outputs of CDISC's ARS example as grids. Every
# numeric cell of each has a complete path to SDTM variables; the review page of issue #31
# shows all five and opens with no network; the planted defects of the display, the trace,
# the page and the vital signs (D14).
REAL3_REVIEW_OUTPUTS = tuple(PILOT_GRIDS)
REAL3_DEFECTS = (*REAL3A_DEFECTS, "D13-review", "D14-vital-signs")
_TRACED = re.compile(r"grid (\S+): (\d+) cells, (\d+) print a number; (\d+) of the (\d+) cells "
                     r"with results have a complete path to SDTM columns")


def _trace_grids(ctx: Context) -> bool:
    """100% of the numeric cells of the five grids have a complete path to SDTM variables:
    the trace of the build passes, and it walked every cell of each of the five."""
    from specfirst.machine import build

    lines: list[str] = []

    def out(line: str) -> None:
        lines.append(line)
        ctx.out(line)

    passed = build.trace(ctx.root, PILOT, _first_build(ctx), out)
    walked = {match.group(1): tuple(int(group) for group in match.groups()[1:])
              for match in map(_TRACED.match, lines) if match}
    for output, (cells, _, _) in PILOT_GRIDS.items():
        found = walked.get(output)
        if found is None:
            ctx.out(f"trace of the grids: {output} was not walked")
            passed = False
            continue
        total, numeric, complete, with_results = found
        if total != cells or not numeric or complete != with_results or numeric > with_results:
            ctx.out(f"trace of the grids: {output}: {total} cells, {numeric} numeric, "
                    f"{complete} of {with_results} with results complete; the gate asks for "
                    f"{cells} cells, every numeric cell with results and every one complete")
            passed = False
    ctx.out(f"trace of the grids: {len(PILOT_GRIDS)} outputs; numeric cells with a complete "
            "path: " + ", ".join(f"{output} {walked[output][1]}" for output in PILOT_GRIDS
                                 if output in walked))
    return passed


def _review_five(ctx: Context) -> bool:
    """The review page of the first build with the five outputs of the example: it loads and
    runs nothing (it opens from the file system with no network), every printed number of
    the five opens a panel that reaches SDTM, and the second build gives the same page."""
    from specfirst.viewer import check, command, model, page

    target, review, text = command.write(ctx.root, PILOT, _first_build(ctx))
    problems = [*review.problems, *check.page_problems(text, review)]
    lines, found = check.acceptance(review, text, REAL3_REVIEW_OUTPUTS)
    for line in lines:
        ctx.out(line)
    second = model.load(ctx.root, PILOT, _first_build(ctx).parent / "second")
    same = page.html(second) == text
    ctx.out(f"review: {target.relative_to(ctx.root)} has {len(text.encode('utf-8'))} bytes, "
            f"{len(review.analyses)} panels of analyses, {len(review.cells)} cells with a panel; "
            f"it loads and runs nothing: {not problems}; the second build of P1 gives the same "
            f"page: {same}")
    for problem in [*problems, *found][:20]:
        ctx.out(f"  {problem}")
    return not problems and not found and same


def _defects_3(ctx: Context) -> bool:
    return _pytest(ctx, "tests/defects", "defects.xml", REAL3_DEFECTS)


def _score(name: str) -> Callable[[Context], bool]:
    """A check of the scorer (specfirst.score.gate), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.score import gate

        return getattr(gate, name)(ctx.root, ctx.out)
    return run


# read-1a: the test of the scorer on the pilot that the gate must see pass.
READ1A_PILOT_TESTS = ("P1-arm-s",)


def _score_pilot_tests(ctx: Context) -> bool:
    return _pytest(ctx, "tests/score", "score.xml", READ1A_PILOT_TESTS)


def _harness(name: str) -> Callable[[Context], bool]:
    """A check of the reader harness (specfirst.harness.gate), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.harness import gate

        return getattr(gate, name)(ctx.root, ctx.out)
    return run


def _harness2b(name: str) -> Callable[[Context], bool]:
    """A check of read-2b (specfirst.harness.gate2b), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.harness import gate2b

        return getattr(gate2b, name)(ctx.root, ctx.out)
    return run


def _api(name: str) -> Callable[[Context], bool]:
    """A check of the reader through the API (specfirst.harness.apigate), by its name."""
    def run(ctx: Context) -> bool:
        from specfirst.harness import apigate

        return getattr(apigate, name)(ctx.root, ctx.out)
    return run


def _exam1(name: str) -> Callable[[Context], bool]:
    """A check of exam-1 (specfirst.exam.gate1), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.exam import gate1

        return getattr(gate1, name)(ctx.root, ctx.out)
    return run


def _exam2(name: str) -> Callable[[Context], bool]:
    """A check of exam-2 (specfirst.exam.sealgate), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.exam import sealgate

        return getattr(sealgate, name)(ctx.root, ctx.out)
    return run


def _read3a(name: str) -> Callable[[Context], bool]:
    """A check of read-3a (specfirst.harness.gate3a), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.harness import gate3a

        return getattr(gate3a, name)(ctx.root, ctx.out)
    return run


def _rounds(name: str) -> Callable[[Context], bool]:
    """A check of read-1d (specfirst.score.roundgate), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.score import roundgate

        return getattr(roundgate, name)(ctx.root, ctx.out)
    return run


def _layers(name: str) -> Callable[[Context], bool]:
    """A check of read-1e (specfirst.score.layergate), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.score import layergate

        return getattr(layergate, name)(ctx.root, ctx.out)
    return run


_REAL1_CHECK = f"specfirst check {PILOT} --build build/p1/{PILOT}/first"


def _gen2_checks() -> tuple[Check, ...]:
    """The checks of the gates gen-2a and gen-2b (specfirst.gen.gate2)."""
    return (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("registry", "specfirst methods", _registry),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("method vectors", "SPECFIRST_STRICT=1 pytest tests/methods -s -q", _method_vectors),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
        Check("kits", "specfirst.gen.gate2.kits_pass: 10 kits, each written twice; P1 to P4",
              _gen2("kits_pass")),
        Check("separation", "specfirst.gen.gate2.separation: every applicable decision, and "
              "the matrix of the 10 kits", _gen2("separation")),
        Check("engines", "specfirst.gen.gate2.engines: the Python and the R engine on every "
              "result", _gen2("engines")),
        Check("splits", "specfirst.gen.gate2.splits: the splits of section 6.7", _gen2("splits")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    )


def _gen2c(name: str) -> Callable[[Context], bool]:
    """A check of the kits of the scope m1 (specfirst.gen.gate2c), by its function name."""
    def run(ctx: Context) -> bool:
        from specfirst.gen import gate2c

        return getattr(gate2c, name)(ctx.root, ctx.out)
    return run


def _gen2c_checks() -> tuple[Check, ...]:
    """The checks of the gate gen-2c: those of gen-2a, on kits of the scope m1."""
    return (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("registry", "specfirst methods", _registry),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("method vectors", "SPECFIRST_STRICT=1 pytest tests/methods -s -q", _method_vectors),
        Check("kits", "specfirst.gen.gate2c.kits_pass: 10 kits of the scope m1, each written "
              "twice; P1 to P4", _gen2c("kits_pass")),
        Check("separation", "specfirst.gen.gate2c.separation: every applicable decision, and "
              "the matrix of the 10 kits", _gen2c("separation")),
        Check("engines", "specfirst.gen.gate2c.engines: the Python and the R engine on every "
              "result", _gen2c("engines")),
        Check("splits", "specfirst.gen.gate2c.splits: the splits of section 6.7",
              _gen2c("splits")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    )


GATES: dict[str, tuple[Check, ...]] = {
    "base-0": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("evidence tests", "SPECFIRST_STRICT=1 pytest tests/evidence -m evidence -s -q",
              _evidence),
        Check("R packages", "Rscript --vanilla env/check_r.R $(cat env/r-packages.txt)",
              _r_packages),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ops-1 (track base; docs/decisions/ADR-034.md): resource gates in code (issue #54),
    # the scan of what a push sends (issue #49), the bounded end of the clean-clone
    # script (review finding N1 of clone-cleanup). No check reads the fetch cache.
    "ops-1": (
        Check("environment", "specfirst doctor", _environment),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("resources", "specfirst.resources.gate_check: every job above its floor here, a "
              "planted floor refused, this run under the heavy lock",
              _root_check(resources.gate_check)),
        Check("planted defects", "pytest " + " ".join(OPS_TEST_FILES) + ": none skipped, the "
              "acceptance tests ran", _ops_tests),
        Check("hook", "specfirst.pushcheck.hook_check: scripts/hooks/pre-push runs, the "
              "allow-list reads, make and CI name it", _root_check(pushcheck.hook_check)),
        Check("pushed tree", "specfirst pushcheck tree HEAD", _root_check(pushcheck.tree_check)),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    "real-1": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("P2 reproduction", f"{_REAL1_CHECK} (its first part)", _p2),
        Check("trace", f"{_REAL1_CHECK} (its second part)", _trace),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -m evidence -s -q",
              _pilot_tests),
        # The checks above read the fetch cache; it must still be what was fetched.
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    "real-2": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("registry", "specfirst methods", _registry),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("method vectors", "SPECFIRST_STRICT=1 pytest tests/methods -s -q", _method_vectors),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("P2 reproduction", f"{_REAL1_CHECK} (its second part)", _p2),
        Check("trace", f"{_REAL1_CHECK} (its third part)", _trace),
        Check("results", f"{_REAL1_CHECK} (its last part)", _results),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/defects -s -q", _defects),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ADR-005, part real-3a: everything the gate of real-2 checks; every cell text of
    # the adverse event summary equals the example's formattedValue or has one
    # classified difference (grids); every numeric cell has a complete path to SDTM
    # variables (trace, which walks the cells since real-3a); the build is
    # deterministic (P1, which covers the grids, the shells, the pages and the graph).
    "real-3a": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("registry", "specfirst methods", _registry),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("method vectors", "SPECFIRST_STRICT=1 pytest tests/methods -s -q", _method_vectors),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("P2 reproduction", f"{_REAL1_CHECK} (its second part)", _p2),
        Check("trace", f"{_REAL1_CHECK} (its third part)", _trace),
        Check("results", f"{_REAL1_CHECK} (its fourth part)", _results),
        Check("grids", f"{_REAL1_CHECK} (its last part)", _grids),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/defects -s -q", _defects_3a),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # PLAN.md section 13.3, real-3: the five outputs of the ARS example are grids, each cell
    # text equal to the example's formatted value or with one classified difference, and
    # each mock shell held against the example's table shell where the kit pins one
    # (grids); 100% of their numeric cells have a complete path to SDTM variables (trace
    # of the grids); the graph build is deterministic (P1); the viewer opens from the file
    # system with no network, with the recomputation of issue #29 that it reads (recompute,
    # review); the planted defects of each (planted defects). The report walks one cell end
    # to end (docs/reports/real-3.md).
    "real-3": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("registry", "specfirst methods", _registry),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("method vectors", "SPECFIRST_STRICT=1 pytest tests/methods -s -q", _method_vectors),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("P2 reproduction", f"{_REAL1_CHECK} (its second part)", _p2),
        Check("trace of the grids", f"{_REAL1_CHECK} (its third part), the five outputs",
              _trace_grids),
        Check("results", f"{_REAL1_CHECK} (its fourth part)", _results),
        Check("grids", f"{_REAL1_CHECK} (its last part), the ARS example", _grids),
        # The review page reads the recomputation of issue #29 (its panels).
        Check("recompute", f"specfirst recompute {PILOT} --build build/p1/{PILOT}/first",
              _recompute),
        Check("review", f"specfirst view {PILOT} --build build/p1/{PILOT}/first", _review_five),
        Check("decisions", f"specfirst.machine.build.decision_checks on build/p1/{PILOT}/first",
              _decisions),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/defects -s -q", _defects_3),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ADR-012, part real-5a of the slice efficacy-first (ADR-015): everything the gate
    # of real-3a checks; the registry entries of ANCOVA, its pairwise comparisons and
    # its dose-response test with their vectors, computed again another way (method
    # vectors, model-vectors); every printed cell of Tables 14-3.01, 14-3.03 and
    # 14-3.05 equals the CSR, parsed again from its pages, or has exactly one class
    # with a proof (efficacy); the decision records hold against the reporting event
    # (decisions); every cell has a complete trace (trace); the build is
    # deterministic (P1); each check has planted defects (method vectors, D9, D10).
    "real-5a": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("registry", "specfirst methods", _registry),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("method vectors", "SPECFIRST_STRICT=1 pytest tests/methods -s -q",
              _method_vectors_5a),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("P2 reproduction", f"{_REAL1_CHECK} (its second part)", _p2),
        Check("trace", f"{_REAL1_CHECK} (its third part)", _trace),
        Check("results", f"{_REAL1_CHECK} (its fourth part)", _results),
        Check("grids", f"{_REAL1_CHECK} (its last part), the ARS example", _grids),
        Check("efficacy", f"{_REAL1_CHECK} (its last part), the CSR tables", _efficacy),
        Check("decisions", f"specfirst.machine.build.decision_checks on build/p1/{PILOT}/first",
              _decisions),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/defects -s -q", _defects_5a),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ADR-012, part real-5b of the slice efficacy-first (ADR-015 and its amendment of
    # real-5b): everything the gate of real-5a checks, for Tables 14-3.11 and 14-3.13;
    # the registry entries of the mixed model and of CMH with their vectors, computed
    # again another way (method vectors); every printed cell of the two tables equals
    # the CSR or has exactly one class with a proof (efficacy); the hint of E22 on the
    # LS means of 14-3.11 is tested (E22 hint); the two engines agree on CMH (CMH,
    # rule R11); each check has planted defects (D11, D12).
    "real-5b": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("registry", "specfirst methods", _registry),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("method vectors", "SPECFIRST_STRICT=1 pytest tests/methods -s -q",
              _method_vectors_5a),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("P2 reproduction", f"{_REAL1_CHECK} (its second part)", _p2),
        Check("trace", f"{_REAL1_CHECK} (its third part)", _trace),
        Check("results", f"{_REAL1_CHECK} (its fourth part)", _results),
        Check("efficacy", f"{_REAL1_CHECK} (its last part), CSR Tables 14-3.11 and 14-3.13",
              _efficacy_5b),
        Check("E22 hint", "the LS means of 14-3.11 against the CSR, at Week 24 and averaged",
              _e22_hint),
        Check("CMH", f"the test.cmh rows of build/p1/{PILOT}/first, Python against R",
              _cmh_engines),
        Check("decisions", f"specfirst.machine.build.decision_checks on build/p1/{PILOT}/first",
              _decisions),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/defects -s -q", _defects_5b),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # real-5 (ADR-015 and its amendment of real-5, ADR-053): the 14 model-based tables of the
    # CSR (delivery D2; PLAN.md section 13.3): everything the gate of real-5b checks, for all
    # 14; the sign-offs of the reference records (tables); the tests of the nine tables of
    # real-5 with their planted defects, run strictly (table tests); the two engines agree on
    # the three CMH tables (CMH, rule R11).
    "real-5": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("registry", "specfirst methods", _registry),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("method vectors", "SPECFIRST_STRICT=1 pytest tests/methods -s -q",
              _method_vectors_5a),
        Check("table tests", f"SPECFIRST_STRICT=1 pytest {' '.join(REAL5_TESTS)} -s -q",
              _table_tests_5),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("P2 reproduction", f"{_REAL1_CHECK} (its second part)", _p2),
        Check("trace", f"{_REAL1_CHECK} (its third part)", _trace),
        Check("results", f"{_REAL1_CHECK} (its fourth part)", _results),
        Check("tables", f"{_REAL1_CHECK} (its last part), the 14 tables of the CSR and the "
              "kit's reference records", _model_based),
        Check("E22 hint", "the LS means of 14-3.11 against the CSR, at Week 24 and averaged",
              _e22_hint),
        Check("CMH", f"the test.cmh rows of build/p1/{PILOT}/first, Python against R",
              _cmh_engines_of(REAL5_CMH)),
        Check("decisions", f"specfirst.machine.build.decision_checks on build/p1/{PILOT}/first",
              _decisions),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/pilot -s -q", _pilot_tests_2),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/defects -s -q", _defects_5),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # real-6 (ADR-042): a reproduction kit on pharmaverse's public test data. The kit
    # assembles from the cache and git holds none of its data (kit); its decisions compiled
    # over catalog@3 and open-default@3 build ADSL, ADAE and ADVS on pharmaversesdtm, held
    # to pharmaverseadam dataset by dataset and variable by variable, every difference
    # explained with a proof and every gold record citing the lines of the admiral template
    # it follows (reproduce); a second run writes the same report (P1); the checks fail on
    # defects planted for them (planted defects).
    # real-4 (ADR-044): the 16 descriptive tables of the CSR (delivery D1), built by the four
    # parts of real-4 and held to their pages of the CSR. The check "descriptive" pins the
    # counts of each of the 16 tables (REAL4_COUNTS) and holds the sign-offs and the change
    # log of the kit's reference records (references.checks; the final review, R2).
    "real-4": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("registry", "specfirst methods", _registry),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("P2 reproduction", f"{_REAL1_CHECK} (its second part)", _p2),
        Check("trace", f"{_REAL1_CHECK} (its third part)", _trace),
        Check("results", f"{_REAL1_CHECK} (its fourth part)", _results),
        Check("descriptive", f"{_REAL1_CHECK} (its last part), the 16 tables of the CSR "
              "and the kit's reference records", _descriptive),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    "real-6": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kit", f"specfirst kit assemble {REPRODUCTION_KIT}", _reproduction_kit),
        Check("reproduce", f"specfirst reproduce {REPRODUCTION_KIT}", _reproduce),
        Check("P1 determinism", f"specfirst reproduce {REPRODUCTION_KIT} again: the same "
              "report.json", _reproduce_again),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/reproduce -s -q",
              _reproduce_defects),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # phmpt-1 (ADR-047): a reproduction kit on the FDA release of mRNA-1273-P201 (Day 57,
    # BLA 125752 S3) on phmpt.org, fetched by member from the S3 objects and never
    # committed. The kit assembles from the cache and git holds none of its data (kit);
    # its decisions compiled over catalog@3 and open-default@3 build ADSL, ADAE and ADVS
    # on the sponsor's SDTM, held to the sponsor's ADaM, every difference explained with
    # a proof, every gold record citing a sponsor's program by names only, and no
    # exception naming a participant (reproduce); a second run writes the same report
    # (P1); the checks fail on defects planted for them (planted defects).
    "phmpt-1": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kit", f"specfirst kit assemble {PHMPT_KIT}", _kit_assembles(PHMPT_KIT)),
        Check("reproduce", f"specfirst reproduce {PHMPT_KIT}", _reproduces(PHMPT_KIT)),
        Check("P1 determinism", f"specfirst reproduce {PHMPT_KIT} again: the same "
              "report.json", _reproduces_again(PHMPT_KIT)),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/phmpt -s -q",
              _phmpt_defects),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # Issue #29 (ADR-021), track real: a generated, standalone recomputation script per
    # analysis of the pilot's three reporting events. Each is run sealed on the reference ADaM
    # and reproduces the gold ARD at full precision (recompute); no script calls any part of
    # the engine (independence); the bundle is deterministic and a reviewer's run of it gives
    # the same bytes (export); a planted break of the engine, one swapped option, is caught by
    # the scripts, and the checks of the scripts fail on defects planted for them (planted
    # break).
    "issue-29": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("recompute", f"specfirst recompute {PILOT} --build build/p1/{PILOT}/first",
              _recompute),
        Check("independence", "the static check of every script, the generator's imports, "
              "the sealed runs", _recompute_independence),
        Check("export", "the bundle generated again; its run_all.sh in a fresh folder",
              _recompute_export),
        Check("planted break",
              "SPECFIRST_STRICT=1 SPECFIRST_RECOMPUTE_REUSE=1 pytest tests/recompute -s -q",
              _recompute_plants),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # Issue #31 (ADR-022), track real: a calculation-first review page of the pilot. The
    # demographics and the table by organ class and term are built as grids and held against
    # the example's formatted values (grids); every cell has a complete trace (trace); the
    # recomputation of issue #29 feeds the panels (recompute); the page loads and runs nothing,
    # draws every kind of edge apart, and on the demographics and AE tables every printed
    # number opens a panel that reaches SDTM and a citation or a house default, and the sheet
    # lists every decision (review); the decision records hold against the reporting events
    # (decisions); the checks fail on defects planted for them (planted defects).
    "issue-31": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("trace", f"{_REAL1_CHECK} (its third part)", _trace),
        Check("grids", f"{_REAL1_CHECK} (its last part), the ARS example", _grids),
        Check("recompute", f"specfirst recompute {PILOT} --build build/p1/{PILOT}/first",
              _recompute),
        Check("review", f"specfirst view {PILOT} --build build/p1/{PILOT}/first", _review),
        Check("decisions", f"specfirst.machine.build.decision_checks on build/p1/{PILOT}/first",
              _decisions),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/defects -s -q",
              _review_defects),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # std-2a (PLAN.md section 13.4, ADR-025): the pilot's gold as decision records over
    # catalog@2 where it covers them, held by result: swapping in the compiled fragment of
    # every catalog record leaves the pilot's ADaM unchanged (by result); every other value
    # is swapped in as evidence; the records hold against the build and its documents
    # (decisions); the check fails on defects planted in the records and sockets.
    "std-2a": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("by result", f"specfirst check {PILOT} --by-result --others, twice",
              _by_result),
        Check("build", f"specfirst build {PILOT} --allow-proposed", _build_pilot),
        Check("decisions", f"specfirst.machine.build.decision_checks on build/kits/{PILOT}",
              _decisions_built),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/byresult -s -q",
              _byresult_defects),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # std-2b (PLAN.md section 13.4, ADR-026): `specfirst rebuild --diff` recompiles, rebuilds
    # what the graph says is affected and diffs it, on compiled builds. For every scripted
    # edit of the pilot's own vector and of SEP01 the rebuild is the full build of the edited
    # vector, byte for byte, and every change is predicted (rebuild); the diffs are the same
    # bytes with a new machine (P1); the check fails on defects planted in the prediction.
    "std-2b": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("rebuild",
              f"specfirst rebuild {PILOT}|sep01 --edit all --full --diff --allow-proposed",
              _rebuild),
        Check("P1 of the diff", "every edit again with a new machine: the same bytes",
              _rebuild_again),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/rebuild -s -q",
              _rebuild_defects),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # std-3 (PLAN.md section 13.4; ADR-028; issue #45): the edit loop. "For the three
    # scripted edits, the changed cells predicted from the graph equal the observed diff"
    # is read as ADR-028, decision 1, reads it: every observed change is predicted, the
    # observed diff is the full build of the edited vector, and the predicted cells that do
    # not change are printed by output (three edits). "An edit with no catalog alternative
    # is flagged as custom and files a proposal. The log is written": the fourth edit of
    # the demo and the log of its folder (three edits). The demo again gives the same bytes
    # (P1); random edits of one to three decisions are held to their full builds; the
    # checks fail on the defects planted for them.
    "std-3": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("three edits", f"bash {EDIT_DEMO} build/gates/std-3/demo-1", _edit_demo),
        Check("P1 of the loop", f"bash {EDIT_DEMO} build/gates/std-3/demo-2: the same bytes",
              _edit_demo_again),
        Check("random edits",
              f"specfirst rebuild {PILOT}|sep01 --random N --full --allow-proposed",
              _edit_random),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/edit -s -q", _edit_defects),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # std-2d (PLAN.md section 13.4; ADR-025, decision 1; ADR-027): the gate of std-2 on the
    # frozen version 3. For every pilot decision the catalog covers, the compiled fragment
    # leaves the ADaM unchanged (by result); the identifiability matrix of the pilot's own
    # vector, every other value rebuilt from gold, has no problem and the pilot's records
    # carry its classes (matrix); made again with every value built in full it is the same
    # bytes (reproducible); the checks fail on defects planted for them.
    "std-2d": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("by result", f"specfirst check {PILOT} --by-result --others, twice",
              _by_result),
        Check("matrix", f"specfirst gen separate {PILOT} --vector own", _own_matrix),
        Check("reproducible", f"specfirst gen separate {PILOT} --vector own --full: the same "
              "bytes", _own_matrix_full),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/separation -s -q",
              _separation_defects),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # Issue #43 (ADR-032), track real: the whole delivered output is compared. The
    # catalogue of accepted text differences loads, is closed both ways and is frozen
    # (frozen, catalogue); every title, column label, population line and footnote of the
    # five outputs with a CSR reference is the CSR's, differs by entries of the catalogue
    # only, or has one class with a proof, with the counts by entry the gate pins (texts);
    # the parsed grid of every CSR page is the whole page (completeness); the cells still
    # hold (efficacy); each check fails on defects planted for it (planted defects).
    "issue-43": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("frozen", "specfirst.compile.gate.frozen_check", _root_check(std1.frozen_check)),
        Check("catalogue", f"specfirst.machine.accepted.load: the version {PILOT} names",
              _accepted),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("completeness", "the words of each CSR page against its parsed grid",
              _completeness),
        Check("efficacy", f"{_REAL1_CHECK} (its last part), CSR Tables 14-3.01 to 14-3.05",
              _efficacy),
        Check("efficacy 5b", f"{_REAL1_CHECK} (its last part), CSR Tables 14-3.11 and 14-3.13",
              _efficacy_5b),
        Check("texts", f"{_REAL1_CHECK} (its last part), the texts of the CSR tables", _texts),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/defects -s -q", _defects_43),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # Issue #39, items 1, 2 and 4 (ADR-032), track real: a frozen record of each reference.
    # Every output with a reference has its record in kit.yaml, as hashes only, and the
    # parse made now is the record's; every record is signed off at its present grid by a
    # role, and the sign-offs and the log of re-pins are append-only in git history
    # (references); the class method_not_in_registry is held by its planted cases and
    # counted apart (method class); each check fails on defects planted for it.
    "issue-39": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kit", f"specfirst kit assemble {PILOT}", _kit),
        Check("P1 determinism", P1_COMMAND, _p1),
        Check("references", f"{_REAL1_CHECK} (its reference records and sign-offs)",
              _references),
        Check("method class", "pytest tests/unit/test_csr_method.py -q; the pilot's cells of "
              "the class", _method_class),
        Check("planted defects", "SPECFIRST_STRICT=1 pytest tests/defects -s -q", _defects_39),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # std-2c1 (PLAN.md section 13.4, ADR-024): version 3, built as a draft and frozen on
    # 2026-12-05. The checks of the standard on the pair (catalog@3, open-default@3), the
    # migration from version 2, and decision 4: the AE summary of the layout template in
    # layout spec v0 equals the grid of layout draft 0 on every kit of the gate gen-2a,
    # cell by cell.
    "std-2c1": _catalog3(),
    # catalog-4a (ADR-029, ADR-030; issues #34, #35, #36, #42): version 4 (frozen on
    # 2026-12-14; a draft when catalog-4a built it). The
    # review of a decision record, provisional defaults, known ambiguous wording, the
    # subjects of ADSL as a decision and the design by definition: the checks of the
    # standard on the pair (catalog@4, open-default@4) and the migration from version 3.
    "catalog-4a": _catalog4(),
    # catalog-4b (ADR-030, decisions 1 to 3; issue #35, items 3 to 5): the compile refuses
    # what nobody confirmed, the stamp, two scores; the checks of catalog-4a and the review
    # list held to docs/state/sme-review.md. The refusal, the stamp, the two scores and the
    # review lines of a log are held to planted defects by the unit tests.
    "catalog-4b": _catalog4(review=True),
    # catalog-4c (ADR-030, decisions 4 to 6; issues #34 and #42): the scoring of asks, the
    # stage-T paragraph on population flags, the stated design of a kit; the checks of
    # catalog-4b and the pilot's design record held to its SAP and its data. The asks, the
    # paragraph and the record are held to planted defects by the unit tests.
    "catalog-4c": _catalog4(review=True, design=True),
    # catalog-5a (ADR-051, decisions 1 to 3; issue #60): the checks of catalog-4b on the pair
    # (catalog@5, open-default@5) and the migration from version 4; the four tables of a
    # planned arm without subjects, on data made for them, against the hand calculation.
    "catalog-5a": _catalog5(),
    # PLAN.md section 13.4: the round trip is exact for every alternative;
    # compiled fragments pass yamaa check and the ARS schema; every entry has
    # at least one public source.
    # From catalog-2c the default pair is version 2; std-1 checks version 1 by label.
    "std-1": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("catalog", f"specfirst catalog {_FIRST}",
              _pair_check(std1.catalog_check, std1.FIRST)),
        Check("public sources", f"specfirst catalog --sources {_FIRST}",
              _pair_check(std1.sources_check, std1.FIRST)),
        Check("round trip", f"specfirst catalog --roundtrip {_FIRST}",
              _pair_check(std1.roundtrip_check, std1.FIRST)),
        Check("yamaa check", f"specfirst catalog --yamaa {_FIRST}",
              _pair_check(std1.yamaa_check, std1.FIRST)),
        Check("yamaa run", f"specfirst catalog --run {_FIRST}",
              _pair_check(std1.run_check, std1.FIRST)),
        Check("ARS schema", f"specfirst catalog --tables {_FIRST}",
              _pair_check(std1.tables_check, std1.FIRST)),
        Check("house standard", f"specfirst house {_FIRST}",
              _pair_check(std1.house_check, std1.FIRST)),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ADR-020: the structure of catalog@2 and open-default@2. The checks of std-1
    # on the new pair, then the checks of the versions themselves.
    "catalog-2a": _catalog2(),
    # ADR-020: the content of catalog@2 and open-default@2 (decision 7), the same
    # checks; at the freeze the check "backlog" holds that no record is still
    # accepted for a frozen version.
    "catalog-2b": _catalog2(),
    # PLAN.md section 13.5 and ADR-005: the gate of gen-1 for the datasets and
    # the decisions of the slice. The environment check covers CDISC CORE.
    "gen-1a": (
        Check("environment", "specfirst doctor", _environment),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("identical hashes", "specfirst.gen.gate.determinism: 10 seeds, generated twice",
              _gen("determinism")),
        Check("CDISC CORE", "specfirst.gen.gate.core: visible and twin of the 10 seeds",
              _gen("core")),
        Check("controlled terms", "specfirst.gen.gate.controlled_terms: values against "
              "the CT package of CORE", _gen("controlled_terms")),
        Check("probes", "specfirst.gen.gate.probe_coverage: every pair of alternatives",
              _gen("probe_coverage")),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ADR-048, part gen-1b: the gate of gen-1 for every M1 decision (PLAN.md section
    # 13.5): the checks of gen-1a on the 10 studies of the scope m1 of the seeds
    # gen-1b-1 to gen-1b-10, each given the vector of scenario n of m1.
    "gen-1b": (
        Check("environment", "specfirst doctor", _environment),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("identical hashes", "specfirst.gen.gate.determinism_m1: 10 seeds of the scope "
              "m1, generated twice", _gen("determinism_m1")),
        Check("CDISC CORE", "specfirst.gen.gate.core_m1: visible and twin of the 10 seeds",
              _gen("core_m1")),
        Check("controlled terms", "specfirst.gen.gate.controlled_terms_m1: values against "
              "the CT package of CORE", _gen("controlled_terms_m1")),
        Check("probes", "specfirst.gen.gate.probe_coverage_m1: every pair of alternatives "
              "of every M1 decision", _gen("probe_coverage_m1")),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # PLAN.md section 13.5 and ADR-005: the gate of gen-2 for the one output of the
    # slice: 10 kits pass P1 to P4, every applicable decision is separated on the twin,
    # the engines agree. gen-2a added a rounding rule to the method registry and two
    # words to the column lineage of the machine: the registry, the method vectors and
    # the tests of the pilot kit are checked with it. Since gen-2b (ADR-023) "applicable"
    # is read as the owner answered finding G1 of its review, and the gate fails on a
    # kit in which a decision that the output reads, and that data could separate, is
    # not separated on the twin (planted). gen-2b, the part that made it so, has the
    # same checks.
    "gen-2a": _gen2_checks(),
    "gen-2b": _gen2_checks(),
    # ADR-048, part gen-2c: the gate of gen-2 for every table family of M1 (PLAN.md
    # section 13.5): 10 kits of the scope m1 of the seed gen-2c pass P1 to P4 (P2 of every
    # output with a hand calculation, P3 with no unused ADaM column, P4 over every output
    # on the twin), every applicable decision is separated, the matrix of the ten kits has
    # no hole, the engines agree, the splits hold (specfirst.gen.gate2c).
    "gen-2c": _gen2c_checks(),
    # ADR-005, part read-1a (PLAN.md section 13.6, read-1 for the slice): the planted
    # defects of section 9.5 that apply to the slice are each detected and attributed
    # to the right layer; the parser control scores 100%. First on a hand-made study
    # and on the pilot (report only), then on the kits of the gate of gen-2a, which the
    # check `kits of gen-2a` writes again from the seed of that gate: on every kit the
    # gold built again is the gold of the kit, the control scores 100% in both stages,
    # no planted defect fails and the sweep of its matrix has no problem; every defect
    # is detected and attributed on at least one kit.
    "read-1a": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("hand-made study", "specfirst.score.gate.hand_table: HAND01 against the table "
              "worked out by hand", _score("hand_table")),
        Check("separation", "specfirst.score.gate.separated: every other value of every "
              "decision, alone on gold", _score("separated")),
        Check("parser control", "specfirst score hand --arm C (both stages)", _score("control")),
        Check("standard alone", "specfirst score hand --arm S (both stages)", _score("arms")),
        Check("planted defects", "specfirst score defects", _score("planted_defects")),
        Check("pilot", "specfirst score pilot (report only)", _score("pilot_report")),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/score -s -q", _score_pilot_tests),
        Check("kits of gen-2a", "specfirst.score.gate.kits: the 10 kits of the seed of the "
              "gate gen-2a, written again; then specfirst score kits", _score("kits")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # read-1b (issue #38, docs/decisions/ADR-033.md): an output is a table family and a
    # variant key; the pilot kit says which output each of its outputs is and states the
    # features of its design; a cut takes every component of a table or none; the planned
    # outputs are scored against those of gold both ways, by variant ID. Each check has
    # its planted case. The pilot report runs with the features the kit states.
    "read-1b": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("output identity", "specfirst.score.gate.identity: specfirst kit cut "
              "cdiscpilot01; the features of the design", _score("identity")),
        Check("planning", "specfirst.score.gate.planning: recall and precision over variant "
              "IDs, on HAND01 and on the example of the issue", _score("planning")),
        Check("pilot", "specfirst score pilot (report only)", _score("pilot_report")),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/score -s -q", _score_pilot_tests),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # read-1c (issue #50, docs/decisions/ADR-033.md): each part of an output is scored
    # apart, and the output takes the strictest verdict of its parts; rows are paired in
    # two passes. The three cases of the issue are planted defects on HAND01; the defects
    # of section 9.5 are still each detected and attributed. The kits of gen-2a are held
    # by the gate read-1a, which runs the same scorer.
    "read-1c": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("hand-made study", "specfirst.score.gate.hand_table: HAND01 against the table "
              "worked out by hand", _score("hand_table")),
        Check("parser control", "specfirst score hand --arm C (both stages)", _score("control")),
        Check("planted defects", "specfirst score defects", _score("planted_defects")),
        Check("parts", "specfirst.score.gate.part_defects: the defects of the parts, and "
              "the first pass alone", _score("part_defects")),
        Check("pilot", "specfirst score pilot (report only)", _score("pilot_report")),
        Check("pilot tests", "SPECFIRST_STRICT=1 pytest tests/score -s -q", _score_pilot_tests),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ADR-005, part gen-3a (PLAN.md section 13.5, gen-3 for the slice; ADR-009): the
    # parser recovers 100% of the decisions from every standard-form document; every
    # natural document passes the slot check and the read-back check; a planted bad
    # rewrite (a changed number) is rejected; each kit records which probes are visible.
    # The tiers, the anchors and the summary pages are checked with them. No model is
    # called: the natural form comes from the store in src/specfirst/gen/rewrites.
    "gen-3a": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kits", "specfirst.gen.gate3.kits_written: the 10 kits of the seed of the gate "
              "gen-2a, each by a process of its own; the tiers of their documents",
              _gen3("kits_written")),
        Check("parser", "specfirst.gen.gate3.parser: 100% of the decisions from the "
              "standard-form documents (with the house standard and the oracle)",
              _gen3("parser")),
        Check("slots", "specfirst.gen.gate3.slots: every decision paragraph of the natural "
              "form", _gen3("slots")),
        Check("read-back", "specfirst.gen.gate3.readback: the verifier's pick for the text of "
              "every paragraph", _gen3("readback")),
        Check("bad rewrite", "specfirst.gen.gate3.bad_rewrite: a changed number is rejected",
              _gen3("bad_rewrite")),
        Check("tiers", "specfirst.gen.gate3.tiers: full, standard, the ask demo and the oracle",
              _gen3("tiers")),
        Check("anchors", "specfirst.gen.gate3.anchors: every citation stands at its anchor",
              _gen3("anchors")),
        Check("visible probes", "specfirst.gen.gate3.visible_probes: listed in kit.yaml and "
              "found in the visible data", _gen3("visible_probes")),
        Check("summary", "specfirst.gen.gate3.summaries: one page per kit", _gen3("summaries")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ADR-049, part gen-3b (PLAN.md section 13.5, gen-3 for every M1 family): the model's
    # rewrites of the catalog's statement templates in two open phrasing families (m1, m2)
    # and the test-only stand-in of the held-out family (h0-test; the real one comes
    # encrypted in gen-3c), read back on two renderings at the level of a template; the
    # documents of every M1 unit, by split and tier; then the checks of gen-3a on the ten
    # kits of the gate seed, whose natural form now comes from the families. No model is
    # called.
    "gen-3b": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("store", "specfirst.gen.gate3b.store: every template of the catalog has an "
              "accepted rewrite in m1, m2 and the stand-in h0-test, held again against gold",
              _gen3b("store")),
        Check("loop", "specfirst.gen.gate3b.loop: a changed number is refused by the loop of "
              "every family", _gen3b("loop")),
        Check("documents", "specfirst.gen.gate3b.documents_all_units: every M1 unit, every "
              "alternative, by split and tier; parser 100%, slots, read-back, families",
              _gen3b("documents_all_units")),
        Check("likeness", "specfirst.gen.gate3b.likeness: m2 further from the standard "
              "form than m1", _gen3b("likeness")),
        Check("held out", "specfirst.gen.gate3b.held_out: the reader is denied the held-out "
              "family, it is a canary source, and no reading note quotes it",
              _gen3b("held_out")),
        Check("kits", "specfirst.gen.gate3.kits_written: the 10 kits of the seed of the gate "
              "gen-2a, each by a process of its own; the tiers of their documents",
              _gen3("kits_written")),
        Check("parser", "specfirst.gen.gate3.parser: 100% of the decisions from the "
              "standard-form documents (with the house standard and the oracle)",
              _gen3("parser")),
        Check("slots", "specfirst.gen.gate3.slots: every decision paragraph of the natural "
              "form", _gen3("slots")),
        Check("read-back", "specfirst.gen.gate3.readback: the recorded read-back of the "
              "rewrite behind every paragraph", _gen3("readback")),
        Check("bad rewrite", "specfirst.gen.gate3.bad_rewrite: a changed number is rejected",
              _gen3("bad_rewrite")),
        Check("tiers", "specfirst.gen.gate3.tiers: full, standard, the ask demo and the oracle",
              _gen3("tiers")),
        Check("anchors", "specfirst.gen.gate3.anchors: every citation stands at its anchor",
              _gen3("anchors")),
        Check("visible probes", "specfirst.gen.gate3.visible_probes: listed in kit.yaml and "
              "found in the visible data", _gen3("visible_probes")),
        Check("summary", "specfirst.gen.gate3.summaries: one page per kit", _gen3("summaries")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ADR-005, part read-2a (PLAN.md section 13.6, read-2 for the slice;
    # docs/decisions/ADR-010.md): a dry run of each arm on one train kit ends within
    # budget with valid output files; the canary scan is clean. The train kit is kit 4
    # of the seed of the gate gen-2a. No check calls a model: the dry run of arm R made
    # with the model is kept in src/specfirst/harness/kept and checked from its record.
    "read-2a": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("kit", "specfirst.harness.gate.kit: kit 4 of the seed of the gate gen-2a, "
              "written again; its gold built again", _harness("kit")),
        Check("skills", "specfirst run skills: core-reader and the reading notes v0 of "
              "the nine units of an M1 kit; the leak check", _harness("skills")),
        Check("task", "specfirst run task: the task folder of the kit, twice; stage T",
              _harness("task")),
        Check("oracle", "specfirst ask: every decision of the task, and an entry the "
              "catalog lacks", _harness("oracle_check")),
        Check("adapter", "specfirst.harness.adapter: the command line and the deny rules",
              _harness("adapter_check")),
        Check("budget", "specfirst.harness.record: a run record against its budget",
              _harness("budget")),
        Check("output files", "specfirst run validate: the rules of ADR-010, decision 6",
              _harness("outputs_check")),
        Check("canary scan", "specfirst.harness.canary: the canaries of each protected "
              "kind", _harness("canary_check")),
        Check("arm S", "specfirst run arm KIT --arm S --score", _harness("arm_s")),
        Check("arm C", "specfirst run arm KIT --arm C --score", _harness("arm_c")),
        Check("arm R, stub reader", "specfirst run arm KIT --arm R --stub PLAN --score; "
              "the run kept and checked", _harness("arm_r_stub")),
        Check("arm R, kept dry run", "specfirst run check src/specfirst/harness/kept/R-... "
              "--kit KIT --score", _harness("arm_r")),
        Check("scratch removed", "the kit, tasks and runs of the gate", _harness("done")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # read-2b (issues #46, #51 and #44; docs/decisions/ADR-031.md): every run record
    # names the exact units it was made with, the inputs it got and what its builder
    # opened; a person's inputs come from gold by a fixed rule; gold has no influence on
    # a task. The kit is that of read-2a. No check calls a model.
    "read-2b": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("unit hashes", "specfirst unit hash all; one line of a note, a line ending, a "
              "stale record, the pairing rule", _harness2b("unit_hashes")),
        Check("person inputs", "specfirst.gen.person: inputs/person/ of kit 4 of the gate "
              "seed, and the check of the generator on planted ones",
              _harness2b("person_inputs")),
        Check("input sets", "specfirst run task KIT --inputs docs|person|extra:shells",
              _harness2b("input_sets")),
        Check("allow list", "specfirst.harness.task.considered: every file of the kit, by "
              "kind, per stage and input set", _harness2b("allow_list")),
        Check("scrambled gold", "specfirst.harness.leak: the task of the kit and of its "
              "scrambled copy; the stub reader on both", _harness2b("scrambled")),
        Check("trace", "specfirst.harness.trace: what the steps before a run open",
              _harness2b("traced")),
        Check("run record", "specfirst run arm KIT --arm S --inputs ...: record version 2",
              _harness2b("records")),
        Check("kept dry run", "specfirst unit current src/specfirst/harness/kept/R-...; its "
              "task from the scrambled copy", _harness2b("kept")),
        Check("scratch removed", "the kit, tasks and runs of the gate", _harness("done")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # The reader through the public API (issues #41 and #53; docs/decisions/ADR-037.md):
    # answers in name/value text read back by slot type; a cache by request hash and a
    # replay that sends nothing; a stop on a rate limit, a refusal or a schema error
    # recorded as a failure, never scored as empty output; a cost ledger per round. No
    # check calls the API: every answer is planted, on the ten kits of the gate seed.
    "read-2c": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("answer schema", "specfirst.harness.answers: the reply schema against the "
              "documented limits of structured outputs", _api("schema")),
        Check("conversion", "specfirst.harness.answers.conversion: the gold of the ten gate "
              "kits, the kept dry run, the pilot's records, a probe of every slot",
              _api("conversion")),
        Check("read back", "specfirst.harness.answers.record_of: the examples of issue #41",
              _api("read_back")),
        Check("request", "specfirst.harness.api.build_request: the request of kit 4 and "
              "its key", _api("request")),
        Check("cache", "specfirst.harness.api.Cache: written once; what it refuses",
              _api("cache")),
        Check("round", "specfirst run round 6: six kits, five answered, one stopped on a "
              "rate limit after five retries (planted answers)", _api("round_")),
        Check("replay", "specfirst run round 6-replay; specfirst run replay: from the "
              "cache, byte for byte, nothing sent", _api("replay")),
        Check("failures", "specfirst run api: a planted refusal, max_tokens stop, HTTP 400 "
              "and spend limit; the settings `fallback` and `stop`", _api("failures")),
        Check("ledger", "specfirst.harness.ledger.problems: the sums against the run "
              "records; the cap", _api("ledger_check")),
        Check("workflow", "specfirst run workflow: .github/workflows/reader.yml",
              _api("workflow_check")),
        Check("no key", "a live run with a planted key: the files it wrote",
              _api("no_key")),
        Check("scratch removed", "the kits, tasks, runs and caches of the gate", _api("done")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    "read-3a": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("record 2", "specfirst run api; specfirst run score: an API run's run.json, "
              "record version 2, scored with its provenance", _read3a("record_2")),
        Check("asks", "specfirst run api: an `asked` answer logged as an ask",
              _read3a("asks")),
        Check("failures", "specfirst run api: a canary in the answer, a build that opened "
              "gold, a task folder with gold: failures, never scored", _read3a("failures")),
        Check("provenance", "fresh, stored, replayed (the kept dry run), none, unknown",
              _read3a("provenance")),
        Check("repeats", "specfirst run round --conditions notes,catalog --repeats 3; "
              "specfirst run repeats; the example of issue #40", _read3a("repeats_check")),
        Check("budget", "ADR-016's rule for every repeat: a round under a cap; run arm --cap",
              _read3a("budget")),
        Check("workflow", "specfirst run workflow: the conditions and the repeats",
              _read3a("workflow_check")),
        # The amendment of K11 to K14 (ADR-038, "Amendment of read-3a", 2026-12-11), and
        # K17 to K22 in read back, cap and unpriced (its second amendment).
        Check("read back", "specfirst run arm --arm R: out/decisions.jsonl cut short or "
              "missing, counted when the run is made: not_read_back, no score; U+2028 in "
              "a line; a canary holding a quote, in a line with U+2028 or a JSON file "
              "over several lines, and every hit the scan found before, but none of a "
              "sentence the task gives, in a line that decodes, a line str.splitlines "
              "breaks, a line that does not decode or a JSON file (but the false alarms "
              "i40.canary-forms names), while a key with its value stays a canary, against "
              "a task that quotes the value, where a piece boundary cuts it at the key's "
              "colon, at the value's opening quote, or inside a value of at most 80 "
              "characters or an object value; a line of out/decisions.jsonl for each "
              "alternative of each key the task asks, its keys in any of four orders: no "
              "canary; a text too deep to decode: "
              "no score; a key not asked or twice: keys",
              _read3a("read_back")),
        Check("cap", "run arm --cap: a run stopped before its record charged at its budget; "
              "one run under a cap at a time in a folder of runs; run probe over a probe "
              "a model answered; a run with no result event charged the most it could "
              "have cost; a model priced after its run, never charged less than its "
              "cost.usd", _read3a("cap")),
        Check("unpriced", "a model with no price: the reason unpriced, after no_end; under a "
              "cap no next run", _read3a("unpriced")),
        Check("plants", "api.preview with the fallback; a kept ledger of another version; "
              "the asks of an API run in the round record", _read3a("plants")),
        Check("scratch removed", "the kits, tasks, runs and caches of the gate",
              _read3a("done")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # exam-1 (issue #37; docs/decisions/ADR-041.md): every item of the reading notes
    # records where it was learned; no rule from a held-out kit; pruning is one way; a
    # held-out kit read beyond its aggregate scores is seen for that unit, and its
    # scores say so. No check calls a model.
    "exam-1": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("provenance", "specfirst run provenance: the notes of every catalog version "
              "against standard/provenance/", _exam1("provenance_check")),
        Check("provenance plants", "the example of issue #37 and one plant per rule, on a "
              "draft after the last version", _exam1("plants")),
        Check("seen list", "specfirst gen seen; kit 6 of a throwaway seed marked seen in a "
              "scratch list", _exam1("seen_list")),
        Check("seen column", "kit 6 scored (arm C) with the committed and the scratch list",
              _exam1("seen_column")),
        Check("scratch removed", "the copies, the kit and the seed file of the gate",
              _exam1("done")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # exam-2 (issue #57; docs/decisions/ADR-041.md, decisions 10 to 16): seed files
    # encrypted to a key only the environment `exam` and the owner's copy hold; the job
    # that opens one, refuses, runs the reader and writes the round records, counts only.
    # A throwaway key pair and planted API answers: no check calls a model.
    "exam-2": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("seeds", "specfirst exam check --history: no plaintext seed in git or its "
              "history; a throwaway key pair; each plant", _exam2("seeds_check")),
        Check("not run", "before the owner's steps: reported, no kit, the job ends well",
              _exam2("not_run_check")),
        Check("refusals", "specfirst exam kits: each refusal before any kit is written; a "
              "second sealed exam refused", _exam2("refusals_check")),
        Check("the job", "exam kits, round (a planted API), record as processes on five dev "
              "kits, then on five sealed kits held to their freeze tag; their output "
              "against #47's content check", _exam2("job_check")),
        Check("workflow", "specfirst exam workflow: .github/workflows/exam.yml; a plant "
              "per rule", _exam2("workflow_check")),
        Check("scratch removed", "the key, the seeds, the state, the kits, the runs and the "
              "records of the gate", _exam2("done")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # The round record (issue #47; docs/decisions/ADR-039.md): what a round of runs scored
    # for one unit, as counts, written once after a content check; no committed round
    # file ever changes. Kits 1 to 5 of the gate seed; no check calls a model.
    "read-1d": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("content check", "specfirst.score.roundcheck.problems: the record of 25 runs on "
              "5 kits; every refused kind planted, in the record and in a run", _rounds("content")),
        Check("round record", "specfirst round record --unit tfl-ae-summary --round 1 --runs "
              "RUNS --kits KITS --out DIR: lines, spread, gap, sets apart; written once; P1; "
              "a module", _rounds("record_check")),
        Check("rounds frozen", "specfirst round check; planted on a repository of its own",
              _rounds("frozen")),
        Check("scratch removed", "the kits, tasks and runs of the gate", _rounds("done")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ADaM in three layers and one end-to-end row per line of a round (issue #52;
    # docs/decisions/ADR-046.md). The kits and runs of read-1d's gate; no check calls a model.
    "read-1e": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("layers on kits", "specfirst.score.layergate.layers_check: the layer of every "
              "ADaM column of the gold builds of 5 kits, P1; a used, a conformance and a "
              "printed value planted", _layers("layers_check")),
        Check("end-to-end rows", "specfirst round record and round show on the 25 runs: ADaM "
              "by layer, results, parts, verdicts, plan, units on the path; three plants",
              _layers("rows_check")),
        Check("content check", "specfirst.score.roundcheck.problems: the record of 25 runs on "
              "5 kits; every refused kind planted, in the record and in a run", _rounds("content")),
        Check("round record", "specfirst round record --unit tfl-ae-summary --round 1 --runs "
              "RUNS --kits KITS --out DIR: lines, spread, gap, sets apart; written once; P1; "
              "a module", _rounds("record_check")),
        Check("rounds frozen", "specfirst round check; planted on a repository of its own",
              _rounds("frozen")),
        Check("scratch removed", "the kits, tasks and runs of the gate", _rounds("done")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # Issue #69 (docs/decisions/ADR-052.md): a study's own folder as a kit. No check calls a
    # model, and the kits it writes lie in the temporary folder of the tests.
    "import-1": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("plants", "SPECFIRST_STRICT=1 pytest tests/unit/test_import_read.py "
              "tests/unit/test_import_draft.py tests/unit/test_import_kit.py "
              "tests/unit/test_import_commands.py -s -q: each plant of ADR-052, and every "
              "command of every parser; none skipped",
              _import1("import-plants.xml", IMPORT1_PLANTS, "tests/unit/test_import_read.py",
                       "tests/unit/test_import_draft.py", "tests/unit/test_import_kit.py",
                       "tests/unit/test_import_commands.py")),
        Check("public files", "SPECFIRST_STRICT=1 pytest tests/importing/test_import_public.py "
              "-s -q: the pilot, LZZT, SAS files and four documents of the cache",
              _import1("import-public.xml", IMPORT1_PUBLIC,
                       "tests/importing/test_import_public.py")),
        Check("folder to table", "SPECFIRST_STRICT=1 pytest tests/importing/"
              "test_import_table.py -s -q: three generated studies as XPT and as Dataset-JSON, "
              "imported, and built from the gold decisions",
              _import1("import-table.xml", IMPORT1_TABLE,
                       "tests/importing/test_import_table.py")),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # Issue #48 (docs/decisions/ADR-040.md): the progress page from git only. Each check of
    # specfirst.progressgate plants its defect; the builds run in processes of their own
    # with the network cut.
    "site-1": (
        Check("environment", "specfirst doctor", _environment),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("workflow", "python -m specfirst.progressgate workflow: pages.yml; seven "
              "planted workflows", _root_check(_progressgate("workflow_check"))),
        Check("same bytes, no network", "python -m specfirst.progressgate twice: two builds "
              "in two processes; a connection under the cut; other API answers; a branch "
              "whose standard cannot be read", _root_check(_progressgate("twice_check"))),
        Check("round files", "python -m specfirst.progressgate rounds: a record of round@0 "
              "committed with a README beside it; a sealed one with a kit ID as its freeze "
              "tag", _root_check(_progressgate("rounds_check"))),
        Check("page", "python -m specfirst.progressgate page: scripts off; stale after 26 "
              "hours (the script is the pinned one, the label, the rule; node runs it in "
              "pages.yml); pushcheck folder; kit IDs; each planted",
              _root_check(_progressgate("page_check"))),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # ADR-040, amendment of site-2: the page as a dashboard. The checks of site-1, then the
    # reading without scripts, the cards of a phone and the colours of both themes, each on
    # the checkout's page and on a page with scored rounds, each with its plants.
    "site-2": (
        Check("environment", "specfirst doctor", _environment),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("workflow", "python -m specfirst.progressgate workflow: pages.yml; seven "
              "planted workflows", _root_check(_progressgate("workflow_check"))),
        Check("same bytes, no network", "python -m specfirst.progressgate twice: two builds "
              "in two processes; a connection under the cut; other API answers; a branch "
              "whose standard cannot be read", _root_check(_progressgate("twice_check"))),
        Check("round files", "python -m specfirst.progressgate rounds: a record of round@0 "
              "committed with a README beside it; a sealed one with a kit ID as its freeze "
              "tag", _root_check(_progressgate("rounds_check"))),
        Check("page", "python -m specfirst.progressgate page: scripts off; stale after 26 "
              "hours (the script is the pinned one, the label, the rule; node runs it in "
              "pages.yml); pushcheck folder; kit IDs; each planted",
              _root_check(_progressgate("page_check"))),
        Check("no-JS reading", "python -m specfirst.progressgate nojs: rows and the table "
              "or what holds them not hidden or clipped, values with their qualifiers, the gap's "
              "sign, build time, rule, Overall per column, filters hidden, labels; fourteen "
              "plants",
              _root_check(_progressgate("nojs_check"))),
        Check("card layout", "python -m specfirst.progressgate cards: the compact card's "
              "lines, data-label, role and column number per cell, the state on top, what each "
              "side hides, no width beyond a phone, nothing that undoes the narrow rule, the "
              "folds and the tiles of a phone; thirty-five plants",
              _root_check(_progressgate("cards_check"))),
        Check("contrast", "python -m specfirst.progressgate contrast: the token pairs of "
              "both themes (WCAG 2 AA), the bar's order, no colour outside the tokens as hex, "
              "a colour function or a word in a property that takes a colour; seven plants",
              _root_check(_progressgate("contrast_check"))),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # Issues #58, #55 and #56 (docs/decisions/ADR-035.md and ADR-036.md): the numbers of
    # the lessons, the issue forms and CODEOWNERS, the sources CI may not fetch, the engine
    # manifest with its fetch and its pin, and the checks of a release. Each check of
    # specfirst.repogate plants its defect. "engines fetch" downloads one wheel by its
    # pinned URL (about 6 MB) into a scratch folder; nothing else leaves the checkout.
    "repo-1": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("lessons", "python -m specfirst.lessons; a number twice, a number left out, "
              "a number main has", _root_check(repogate.lessons_check)),
        Check("issue forms and owners", "specfirst.repogate.community_check: the required "
              "fields of each form; CODEOWNERS for each path CLAUDE.md names",
              _root_check(repogate.community_check)),
        Check("sources in CI", "specfirst fetch --ci: a source with ci_fetchable: false is "
              "skipped and named", _root_check(repogate.sources_check)),
        Check("study data in git", "specfirst.kit.tracked_data_problems on the maintained "
              "files; a data file in a new kit folder", _root_check(repogate.tracked_check)),
        Check("engine manifest", "specfirst engines manifest --check",
              _root_check(repogate.manifest_check)),
        Check("engines fetch", "specfirst engines fetch, then --verify; a wrong SHA-256; "
              "a pin of a superseded entry", _root_check(repogate.engines_check)),
        Check("release", "python -m specfirst.release check; the changelog without a "
              "decision record", _root_check(repogate.release_check)),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
    # Issue #32 (ADR-045), track methods: the survival conventions. The registry holds the
    # Kaplan-Meier estimate, the log-rank test and the Cox model with its ties as an option
    # (registry, engine manifest); their vectors agree with both implementations and with
    # exact arithmetic, every pair of ties differs on tied event times, the curve data are
    # compared as multisets per time, and every option and convention planted wrong is seen
    # (method vectors); on the pilot's ADTTE the engines agree (rule R11), their curves are
    # the same multiset though ordered apart at tied times, the ties give three hazard
    # ratios, scripts of R survival reproduce every row and see planted breaks (survival).
    "issue-32": (
        Check("environment", "specfirst doctor", _environment),
        Check("pins", "specfirst fetch --verify", _pins),
        Check("lint", "ruff check .", _lint),
        Check("registry", "specfirst methods", _registry),
        Check("engine manifest", "specfirst engines manifest --check",
              _root_check(repogate.manifest_check)),
        Check("unit tests", 'pytest -m "not evidence" -q', _unit_tests),
        Check("method vectors", "SPECFIRST_STRICT=1 pytest tests/methods -s -q",
              _method_vectors_32),
        Check("survival", "SPECFIRST_STRICT=1 pytest tests/survival -s -q", _survival_pilot),
        Check("lessons", "python -m specfirst.lessons", _root_check(repogate.lessons_check)),
        Check("cache untouched", "specfirst fetch --verify", _pins),
        Check("ASCII", "python -m specfirst.asciicheck", _ascii),
    ),
}


def head(root: Path) -> tuple[str, bool | None]:
    """The commit of the checkout, and whether its tree is clean (None: git could not tell)."""
    env = {**os.environ, **git_env(root)}

    def git(*args: str) -> str | None:
        done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, env=env)
        return done.stdout.strip() if done.returncode == 0 else None

    commit = git("rev-parse", "HEAD")
    status = git("status", "--porcelain")
    return commit or "unknown", None if status is None else status == ""


def run_gate(
    root: Path,
    wp: str,
    checks: tuple[Check, ...] | None = None,
    echo: Callable[[str], None] = print,
    require_clean: bool = False,
) -> int:
    """Run the checks of a gate. With require_clean, uncommitted changes fail it."""
    checks = GATES.get(wp) if checks is None else checks
    if checks is None:
        echo(f"no gate is defined for '{wp}' yet; defined: {', '.join(sorted(GATES))}")
        return 2
    commit, clean = head(root)  # before the log folder appears in the tree
    state = {True: "clean", False: "with uncommitted changes", None: "state unknown"}[clean]
    ctx = Context(root, wp, echo)
    ctx.commit = commit

    def end(ok: bool) -> int:
        ctx.out(f"GATE {wp}: {'PASS' if ok else 'FAIL'}")
        ctx.progress(event="end", result="PASS" if ok else "FAIL")
        return 0 if ok else 1

    try:
        ctx.out(f"gate {wp} at commit {commit} ({state})")
        ctx.progress(event="start", checks=len(checks))
        if require_clean and clean is not True:
            ctx.out("--clean: the gate counts only on a tree without uncommitted changes")
            return end(False)
        if os.environ.get("SPECFIRST_REWRITES"):
            # The kits of a gate take their natural form from the store of the repository
            # (docs/decisions/ADR-009.md, decision 5); another store gives other kits.
            ctx.out("SPECFIRST_REWRITES is set: a gate writes and judges kits from the store "
                    "of the repository only; unset it")
            return end(False)
        results: list[tuple[str, bool, float]] = []
        for number, check in enumerate(checks, start=1):
            ctx.out("")
            ctx.out(f"== [{number}/{len(checks)}] {check.name}: {check.shows}")
            at = {"check": check.name, "number": number, "of": len(checks)}
            ctx.progress(**at, result="started")
            started = time.monotonic()
            try:
                passed = bool(check.run(ctx))
            except Exception as error:  # a crashing check is a failing check
                ctx.out(f"{type(error).__name__}: {error}")
                passed = False
            seconds = time.monotonic() - started
            ctx.out(f"-- {'PASS' if passed else 'FAIL'} {check.name} ({seconds:.1f} s)")
            ctx.progress(**at, result="PASS" if passed else "FAIL", seconds=round(seconds, 1))
            results.append((check.name, passed, seconds))
        ctx.out("")
        for name, passed, seconds in results:
            ctx.out(f"{'PASS' if passed else 'FAIL'}  {name:15s} {seconds:8.1f} s")
        return end(all(passed for _, passed, _ in results))
    finally:
        ctx.close()
