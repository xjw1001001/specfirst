"""ops-3, rule R5 on the code itself: break one thing at a time and run the tests that must fail.

    python docs/reports/ops-3.planted.py

Run under Linux or WSL with the environment of this checkout. Each defect is planted in a
throwaway clone of HEAD of its own, four at a time; nothing in this checkout is changed and
the clones are deleted at the end.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from specfirst.paths import git_env, repo_root

PARTS = "src/specfirst/unitparts.py"
REPORT = "src/specfirst/unitreport.py"
GATES = "src/specfirst/gates.py"

# What is broken, the file, the text to break (there exactly once), the text in its place, and
# the tests that must fail.
PLANTED = [
    ("a test that did not run is not missed", PARTS,
     'for name in sorted(set(collected) - set(ran))]', 'for name in ()]',
     "test_a_collected_test_that_did_not_run_is_named",
     "test_a_file_that_the_split_leaves_out_is_named"),
    ("a test that ran twice is not seen", PARTS, "if len(parts) > 1]", "if len(parts) > 99]",
     "test_a_test_that_ran_twice_is_named"),
    ("a bad exit code is believed", PARTS, "        elif code != 0:\n", "        elif False:\n",
     "test_a_part_with_a_bad_exit_code_fails_although_its_tests_passed"),
    ("a failed test is not named", PARTS, "if category in FAILS]", "if False]",
     "test_a_test_that_fails_fails_the_check_with_its_output"),
    ("the output of a part that failed is left out", PARTS, '.split("\\n") if bad else _sections',
     '.split("\\n") if False else _sections',
     "test_a_part_that_hangs_is_stopped_with_every_process_under_it"),
    ("a part without a report passes", PARTS, "        elif status is None:\n",
     "        elif False:\n",
     "test_a_part_that_ends_without_a_report_fails_and_names_the_test_it_was_in"),
    ("a part ended by a signal is not told apart", PARTS, "        elif code < 0:\n",
     "        elif False:\n", "test_a_part_ended_by_a_signal_fails_and_is_named"),
    ("the limit of a silent part is nine times as long", PARTS,
     "if now - self.heard <= self.silent_s:", "if now - self.heard <= self.silent_s * 9:",
     "test_a_part_that_hangs_is_stopped_with_every_process_under_it"),
    ("a process that lost its parent outlives the part (review V9)", PARTS,
     "            left = _started_in(self.temporary)\n", "            left = []\n",
     "test_a_part_that_hangs_is_stopped_with_every_process_under_it"),
    ("a test that ends without a result passes (review V1)", PARTS,
     '                if not entry["as"]:\n', "                if False:\n",
     "test_a_test_that_ends_without_a_result_fails"),
    ("PYTEST_ADDOPTS of the shell reaches the parts (review V1)", PARTS,
     'SHELL_OPTIONS = ("PYTEST_ADDOPTS", "PYTEST_PLUGINS")', 'SHELL_OPTIONS = ("PYTEST_PLUGINS",)',
     "test_options_of_the_shell_do_not_change_which_tests_run[k]",
     "test_options_of_the_shell_do_not_change_which_tests_run[setup-only]"),
    ("PYTEST_PLUGINS of the shell reaches the parts (review V1)", PARTS,
     'SHELL_OPTIONS = ("PYTEST_ADDOPTS", "PYTEST_PLUGINS")', 'SHELL_OPTIONS = ("PYTEST_ADDOPTS",)',
     "test_options_of_the_shell_do_not_change_which_tests_run[plugin]"),
    ("a file skipped whole is not counted (review V3)", PARTS, ", skipped=len(suite.skipped))",
     ")", "test_a_file_skipped_as_a_whole_is_counted_with_its_reason"),
    ("a part that ran too few tests is not marked (review V4)", PARTS,
     "bool(found.problems) or Counter(found.ran) != expected[part.name]", "bool(found.problems)",
     "test_a_collected_test_that_did_not_run_is_named"),
    ("the folder of a part that failed is not named (review V15)", PARTS,
     '                    out(f"{part.name}: its folder is kept: {part.folder}")\n', "",
     "test_a_check_stopped_after_a_part_failed_has_named_its_folder"),
    ("SIGTERM leaves the parts and their folder (review V5)", PARTS,
     "    signal.signal(signal.SIGTERM, end)\n", "    pass\n",
     "test_a_gate_that_is_stopped_leaves_no_part_behind[SIGTERM]"),
    ("a second SIGTERM cuts the clean-up short (review V16)", PARTS,
     "        signal.signal(signal.SIGTERM, signal.SIG_IGN)", "        pass",
     "test_a_gate_that_is_stopped_leaves_no_part_behind[SIGTERM again and again]"),
    ("SIGTERM is not given back after the check (review V16)", PARTS,
     "        signal.signal(signal.SIGTERM, signal.SIG_DFL)\n", "        pass\n",
     "test_after_the_check_sigterm_does_again_what_it_did"),
    ("only the part is stopped, not what runs under it (review V16)", PARTS,
     "_kill(resources._tree(self.process.pid))", "_kill([self.process.pid])",
     "test_a_part_that_hangs_is_stopped_with_every_process_under_it"),
    ("a test that ran and was not collected is not seen (review V7)", PARTS,
     "for name in sorted(set(ran) - set(collected))]", "for name in ()]",
     "test_a_test_that_ran_and_was_not_collected_is_named"),
    ("a test collected twice is not seen (review V7)", PARTS, "if count > 1]", "if count > 99]",
     "test_a_test_collected_twice_is_named"),
    ("by hand the exit code is always 0 (review V7)", PARTS, "return 0 if passed else 1",
     "return 0",
     "test_by_hand_the_exit_code_is_the_verdict_and_weights_come_from_a_run_that_passed"),
    ("weights are written from a run that failed (review V7)", PARTS,
     "if passed and options.write_weights:", "if options.write_weights:",
     "test_by_hand_the_exit_code_is_the_verdict_and_weights_come_from_a_run_that_passed"),
    ("when the check breaks its parts go on (review V7)", PARTS,
     "            part.stop()\n        if not kept:", "            pass\n        if not kept:",
     "test_when_the_check_itself_breaks_its_parts_are_stopped_and_their_folder_deleted"),
    ("weights are not checked (review V7)", PARTS, "type(value) in (int, float) and value > 0",
     "True", "test_a_weights_file_that_cannot_be_read_is_named[zero]",
     "test_a_weights_file_that_cannot_be_read_is_named[text]"),
    ("the silent limit is ten minutes (review V7)", PARTS, "SILENT_S = 3600.0", "SILENT_S = 600.0",
     "test_the_numbers_are_those_of_the_amendment"),
    ("no memory is kept beside the parts (review V7)", PARTS, "SPARE_GB = 1.0", "SPARE_GB = 0.0",
     "test_the_numbers_are_those_of_the_amendment"),
    ("a part does not know who started it (review V10)", REPORT,
     'config.getoption("--unit-runner") or os.getppid()', "os.getppid()",
     "test_a_part_whose_gate_ended_before_it_began_runs_no_test"),
    ("an error while collecting is passed over", PARTS,
     "if suite.problems or not suite.collected:", "if False:",
     "test_an_error_while_collecting_fails_and_no_part_starts",
     "test_a_suite_without_a_test_fails"),
    ("the parts do not see SPECFIRST_STRICT", PARTS,
     'env=dict(environ, PYTHONUNBUFFERED="1",',
     'env=dict(environ, PYTHONUNBUFFERED="1", SPECFIRST_STRICT="",',
     "test_strict_turns_a_skip_into_a_failure_in_every_part"),
    ("the split takes the files in the order they come", PARTS,
     "for name in sorted(set(files), key=lambda name: "
     "(-weights.get(name, DEFAULT_WEIGHT), name)):",
     "for name in list(files)[::-1]:", "test_the_split_depends_on_the_names_and_the_weights_alone"),
    ("one part at a time, always", PARTS, "while waiting and len(running) < most:",
     "while waiting and len(running) < 1:", "test_parts_run_at_the_same_time"),
    ("memory is not asked", PARTS, "if running == 0 or available is None or",
     "if True or available is None or",
     "test_with_memory_short_the_parts_run_one_after_the_other_and_all_of_them"),
    ("more parts than processors", PARTS, "max(1, min(workers, _processors()))", "workers",
     "test_no_more_parts_at_a_time_than_processors"),
    ("the parts leave the processors of the slot", PARTS, "cwd=root, stdin=subprocess.DEVNULL,",
     "cwd=root, stdin=subprocess.DEVNULL, "
     "preexec_fn=lambda: os.sched_setaffinity(0, range(os.cpu_count())),",
     "test_the_parts_stay_on_the_processors_of_the_slot"),
    ("the parts share one temporary folder", PARTS, ", TMPDIR=str(self.temporary)))", "))",
     "test_each_part_has_a_temporary_folder_of_its_own_not_beside_the_checkout"),
    ("the folders of the parts lie beside the checkout", PARTS,
     'tempfile.mkdtemp(prefix="specfirst-parts-")',
     'tempfile.mkdtemp(prefix="specfirst-parts-", dir=root.parent)',
     "test_each_part_has_a_temporary_folder_of_its_own_not_beside_the_checkout"),
    ("the folder of a part that failed is deleted", PARTS, "                    kept = True\n",
     "                    pass\n", "test_the_folder_of_a_part_that_failed_is_kept_and_named"),
    ("a part goes on when its gate has ended", REPORT, "if os.getppid() != self.runner:",
     "if False:", "test_a_gate_that_is_stopped_leaves_no_part_behind[SIGKILL]"),
    ("the total leaves out what the collection deselected", PARTS,
     "counts = Counter(deselected=suite.deselected, ", "counts = Counter(",
     "test_every_collected_test_runs_once_and_the_total_reads_as_pytest_writes_it"),
    ("the reasons of skips and the warnings are left out of the log", PARTS,
     "    return lines[first:-1]\n", "    return []\n",
     "test_every_collected_test_runs_once_and_the_total_reads_as_pytest_writes_it"),
    ("the gate runs the suite in one process again", GATES,
     "    return unitparts.run(ctx.root, ctx.out)\n",
     '    return ctx.command([sys.executable, "-m", "pytest", "-m", "not evidence", "-q"]) == 0\n',
     "test_the_check_of_a_gate_runs_the_parts"),
]


def clone(source: Path, target: Path) -> Path:
    subprocess.run(["git", "clone", "-q", str(source), str(target)], check=True)
    return target


def tests(folder: Path, *names: str) -> str:
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         f"--basetemp={folder}-t/pytest",
         "--tb=no", *([f"tests/unit/test_unitparts.py::{name}" for name in names]
           or ["tests/unit/test_unitparts.py"])],
        cwd=folder, capture_output=True, text=True, timeout=900,
        env=dict(os.environ, PYTHONPATH=str(folder / "src"), PYTHONDONTWRITEBYTECODE="1",
                 TMPDIR=f"{folder}-t"))
    return done.stdout.rstrip("\n").split("\n")[-1]


def main() -> int:
    root = repo_root()
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, env=git_env(root), check=True,
                          capture_output=True, text=True).stdout.strip()
    common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            cwd=root, env=git_env(root), check=True, capture_output=True,
                            text=True).stdout.strip()
    missed = 0
    with tempfile.TemporaryDirectory(prefix="ops-3-planted-") as scratch:
        whole = clone(Path(common), Path(scratch, "whole"))
        subprocess.run(["git", "checkout", "-q", "--detach", head], cwd=whole, check=True)
        subprocess.run(["git", "branch", "-qf", "planted", head], cwd=whole, check=True)
        subprocess.run(["git", "checkout", "-q", "planted"], cwd=whole, check=True)
        Path(f"{whole}-t").mkdir()

        def one(number: int) -> tuple[int, list[str]]:
            what, name, old, new, *names = PLANTED[number]
            folder = clone(whole, Path(scratch, f"{number:02d}"))
            Path(f"{folder}-t").mkdir()
            path = folder / name
            text = path.read_text(encoding="ascii")
            said = [f"== planted: {what}"]
            if text.count(old) != 1:
                return 1, [*said, f"{name}: the text to break is there {text.count(old)} times"]
            path.write_bytes(text.replace(old, new).encode("ascii"))
            # Each test by itself: every one named must fail, not one of them.
            bad = 0
            for test in names:
                line = tests(folder, test)
                caught = " failed" in line
                said.append(f"{test}: {line}: {'caught' if caught else 'NOT caught'}")
                bad += not caught
            return bad, said

        print(f"HEAD {head[:12]}; {len(PLANTED)} defects")
        with ThreadPoolExecutor(4) as pool:
            for bad, said in pool.map(one, range(len(PLANTED))):
                missed += bad
                print("\n".join(said), flush=True)
        print(f"== nothing planted: {tests(whole)}")
    print(f"tests that did not catch their defect: {missed}")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
