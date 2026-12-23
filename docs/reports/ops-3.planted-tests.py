"""ops-3, rule R5 on the mended tests: break the code, one thing at a time, and run the tests.

    python docs/reports/ops-3.planted-tests.py [text of a defect]

Run under Linux or WSL with the environment of this checkout. Each defect is planted in a
throwaway clone of HEAD, one after the other; nothing in this checkout is changed. The limit of
the tests (HANG_S, 300 s) is set to 20 s in the clone, so that a test that fails at its limit
fails sooner; what must not be waited for stays at 900 s. Where the defect is the length of a
limit (REAL) it stays 300 s: at 20 s a test would catch what it lets pass at 300 (review of the
mended tests, W1).

SLOW is the other half: the code is right and stops for some seconds at a place where a busy
machine may stop it. Each test named must pass.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from specfirst.paths import git_env, repo_root

CODE = "src/specfirst/resources.py"
CONFTEST = "tests/conftest.py"
PARTS = "src/specfirst/unitparts.py"
REPORT = "src/specfirst/unitreport.py"
SCRIPT = "scripts/clean_clone_gate.sh"
R, C, U = (f"tests/unit/test_{name}.py" for name in ("resources", "clean_clone", "unitparts"))
TWO = "test_of_two_heavy_jobs_the_second_waits_then_runs"
BOTH = "test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed"
FIRST = "test_with_slot_0_held_a_second_job_takes_slot_1_at_once"
CALLER = "test_a_job_whose_caller_holds_the_lock_does_not_take_it_again"
ENDED = "test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody"
RESERVE = "test_under_the_reserve_slot_1_is_let_go_and_the_job_waits_for_slot_0"
LEFT = "test_a_process_left_behind_keeps_neither_the_script_nor_the_lock"
HAND = "test_the_script_wrapped_by_hand_in_slot_1_leaves_no_slot_behind"
STOPPED = "test_a_gate_that_is_stopped_leaves_no_part_behind"
HANGS = "test_a_part_that_hangs_is_stopped_with_every_process_under_it"

LOCK = ('resources lock "${fdargs[@]}" --job "clean-clone $wp" --pid $$ --floor clean-clone \\\n'
        '  --checkout "$(basename "$here")" || exit $?')
CLOSED = '    for fd in "${lockfds[@]}"; do\n      eval "exec ${fd}<&-"\n    done\n'

# What is broken; the file with the texts to break and those in their place (each there once);
# and the tests that must fail, by file.
PLANTED = [
    ("a job of the code runs although the slot is held", CODE,
     [("    except BlockingIOError:\n        return False\n",
       "    except BlockingIOError:\n        return True\n")],
     R, [f"{TWO}[code-code]", f"{TWO}[hand-code]", f"{BOTH}[0]", f"{BOTH}[1]", RESERVE,
         "test_the_wait_has_a_limit", "test_with_no_slot_free_in_time_the_job_is_refused",
         "test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not"]),
    ("a job of the code says that it waits and runs all the same", CODE,
     [("            elif _flock_within(fds[0], min(SLOT_POLL_S, left)):",
       "            elif True:")],
     R, [f"{TWO}[code-code]", f"{TWO}[hand-code]", f"{BOTH}[0]", f"{BOTH}[1]", RESERVE]),
    ("a job of the code lets its slot go before its command", CODE,
     [("    _write_holder(locks[slot], holder, job, checkout)\n    before",
       "    fcntl.flock(opened[slot], fcntl.LOCK_UN)\n"
       "    _write_holder(locks[slot], holder, job, checkout)\n    before")],
     R, [f"{TWO}[code-hand]", f"{TWO}[code-code]", f"{FIRST}[code]",
         "test_the_lock_can_be_put_on_an_open_file_of_a_shell"]),
    ("the command of a job inherits the lock", CODE,
     [("    return os.open(lock, os.O_RDONLY | os.O_CREAT | os.O_NOCTTY, 0o666)\n",
       "    fd = os.open(lock, os.O_RDONLY | os.O_CREAT | os.O_NOCTTY, 0o666)\n"
       "    os.set_inheritable(fd, True)\n    return fd\n"),
      ("            return subprocess.call(rest)\n",
       "            return subprocess.call(rest, close_fds=False)\n")],
     R, ["test_the_lock_is_freed_when_its_holder_is_killed"]),
    ("a lock whose taker has ended is not seen (lesson 126)", CODE,
     [("    if _locks_pid(lock) is not None or _keeper(lock) is not None:",
       "    if _locks_pid(lock) is not None:")],
     R, ["test_a_lock_kept_after_its_taker_ended_is_held"]),
    ("the limit of the wait is not read", CODE,
     [("        return max(0.0, float(text))\n", "        return DEFAULT_WAIT_S\n")],
     R, ["test_the_wait_has_a_limit", "test_with_no_slot_free_in_time_the_job_is_refused",
         "test_a_waiter_refused_at_the_limit_says_who_is_ahead_and_removes_its_ticket"]),
    ("the caller's slot is not found", CODE,
     [("        ancestor = holding_ancestor(path)\n", "        ancestor = None\n")],
     R, [f"{CALLER}[hand]", f"{CALLER}[code]", f"{CALLER}[hand, file closed]",
         "test_a_job_under_a_wrapper_of_slot_1_takes_no_slot"]),
    ("a note is believed though its process holds nothing", CODE,
     [('    if note is not None and _alive(note["pid"]) and holds_lock(note["pid"], lock, proc):',
       "    if note is not None:")],
     R, ["test_a_note_of_a_holder_that_ended_is_not_believed"]),
    ("the helper locks files of its own, not the shell's", CODE,
     [("            acquire(args.job, fds=args.fd, pid=args.pid,",
       "            acquire(args.job, fds=None, pid=args.pid,")],
     R, ["test_the_lock_can_be_put_on_an_open_file_of_a_shell"]),
    ("the ticket names the helper, not the script it waits for", CODE,
     [("_Queue(holder, job, checkout))", "_Queue(os.getpid(), job, checkout))")],
     R, ["test_the_helper_of_the_script_waits_in_the_queue_for_the_script"]),
    ("a thread waits without a limit", CODE,
     [("            if time.monotonic() >= deadline:\n", "            if False:\n")],
     R, ["test_a_thread_waits_for_the_lock_without_a_signal"]),
    ("the alarm comes a hundred times too late", CODE,
     [("        signal.setitimer(signal.ITIMER_REAL, seconds)\n",
       "        signal.setitimer(signal.ITIMER_REAL, seconds * 100)\n")],
     R, ["test_the_wait_in_the_main_thread_ends_by_an_alarm_and_restores_the_handler"]),
    ("the handler of the alarm is not given back", CODE,
     [("        signal.signal(signal.SIGALRM, before)\n", "        pass\n")],
     R, ["test_the_wait_in_the_main_thread_ends_by_an_alarm_and_restores_the_handler"]),
    ("only slot 0 is asked", CODE,
     [("        for slot, fd in enumerate(fds):\n            if not _flock_now(fd):",
       "        for slot, fd in enumerate(fds[:1]):\n            if not _flock_now(fd):")],
     R, [f"{FIRST}[hand]", f"{FIRST}[code]", f"{BOTH}[1]",
         "test_a_free_slot_with_no_waiter_is_taken_at_once_and_no_ticket_written",
         "test_the_gate_check_passes_in_slot_1"]),
    ("a job that waits asks slot 0 alone", CODE,
     [("            elif _flock_within(fds[0], min(SLOT_POLL_S, left)):",
       "            elif _flock_within(fds[0], left):")],
     R, [f"{BOTH}[1]", "test_a_waiter_that_cannot_write_its_ticket_says_so_and_waits_without_a_"
         "place", "test_the_helper_of_the_script_waits_in_the_queue_for_the_script"]),
    ("slot 1 is kept whatever the memory", CODE,
     [("            why = _slot_memory(slot, floor_of) if slot > 0 else None\n",
       "            why = None\n")],
     R, [RESERVE, "test_slot_1_asks_the_floor_of_the_job_and_4_gb_more",
         "test_a_planted_memory_is_read_and_named"]),
    ("nobody is seen waiting by hand", CODE,
     [('        if _comm(pid, proc) != "flock":', '        if _comm(pid, proc) != "nobody":')],
     R, ["test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not"]),
    ("cancel sends nothing", CODE,
     [("                    os.kill(member, signal.SIGTERM)\n",
       "                    os.kill(member, 0)\n")],
     R, ["test_cancel_stops_a_waiting_job_of_this_checkout_and_says_so",
         "test_cancel_stops_only_its_own_job_and_by_its_exact_name",
         "test_cancel_stops_a_holder_only_with_holder"]),
    ("cancel takes a name that holds the one asked", CODE,
     [('        if note.get("job") != job:\n', '        if job not in str(note.get("job")):\n')],
     R, ["test_cancel_stops_only_its_own_job_and_by_its_exact_name"]),
    ("cancel stops a holder without --holder", CODE,
     [("        if holds and not holder:\n", "        if False:\n")],
     R, ["test_cancel_stops_a_holder_only_with_holder"]),
    ("cancel believes a pid used again", CODE,
     [("        if process_start(pid) != start:\n", "        if False:\n")],
     R, ["test_cancel_stops_no_process_but_the_one_recorded"]),
    ("a later job asks the slots before an older waiter", CODE,
     [("            if not ahead:\n                slot = ask()\n",
       "            if True:\n                slot = ask()\n")],
     R, ["test_a_later_job_does_not_take_a_slot_before_an_older_waiter"]),
    ("a waiter that has ended keeps its place", CODE,
     [("    except OSError:\n        return False\n    fields = stat.rsplit(\")\", 1)[-1].split()"
       "  # from field 3, the state\n    if not fields or fields[0] in (\"Z\", \"X\"):\n"
       "        return False\n    return start is None or (len(fields) > 19 and fields[19] == "
       "str(start))\n",
       "    except OSError:\n        return True\n    return bool(stat)\n")],
     R, [f"{ENDED}[ended]", f"{ENDED}[zombie]", f"{ENDED}[pid used again]"]),
    ("a ticket that names no live job is left", CODE,
     [("        elif remove:\n            with", "        elif False:\n            with")],
     R, [f"{ENDED}[{how}]" for how in ("ended", "zombie", "pid used again", "unreadable",
                                       "no start")]),
    ("a job writes a ticket though a slot is free", CODE,
     [("            ahead = queue.ahead()\n            if not ahead:\n",
       "            queue.path or queue.enter()\n            ahead = queue.ahead()\n"
       "            if not ahead:\n")],
     R, ["test_a_free_slot_with_no_waiter_is_taken_at_once_and_no_ticket_written"]),
    ("the queue goes from the last to the first", CODE,
     [("        return [ticket for ticket in live if ticket.place < (self.arrival, self.pid)]",
       "        return [ticket for ticket in live if ticket.place > (self.arrival, self.pid)]")],
     R, ["test_waiters_take_the_slots_in_the_order_they_came_and_doctor_lists_them"]),
    ("a job leaves its ticket behind", CODE,
     [("    finally:\n        queue.leave()\n", "    finally:\n        pass\n")],
     R, ["test_a_waiter_refused_at_the_limit_says_who_is_ahead_and_removes_its_ticket",
         "test_a_later_job_does_not_take_a_slot_before_an_older_waiter"]),
    ("a ticket that was removed is not written again", CODE,
     [("            self._write()  # removed", "            pass  # removed")],
     R, ["test_a_waiter_whose_ticket_is_removed_writes_it_again"]),
    ("a ticket that cannot be written is not told", CODE,
     [("                if trouble is not None:\n", "                if False:\n")],
     R, ["test_a_waiter_that_cannot_write_its_ticket_says_so_and_waits_without_a_place"]),
    ("a job is not moved to the processors of its slot", CODE,
     [("    cpus = _pin(slot, 0 if pid is None else pid)\n", "    cpus = []\n")],
     R, ["test_a_job_runs_on_the_processors_of_its_slot",
         "test_slots_2_and_3_run_on_processors_8_to_15"]),
    ("a second run of CORE does not wait", CODE,
     [("            if not _flock_within(fd, limit):\n", "            if False:\n")],
     R, ["test_two_runs_of_core_never_overlap"]),

    ("the script takes no slot", SCRIPT, [(LOCK, ":")],
     C, ["test_a_run_takes_the_lock_holds_the_floor_and_deletes_its_clone[False]",
         "test_a_second_job_waits_for_the_lock_then_runs",
         "test_the_wait_for_the_lock_has_a_limit",
         "test_with_slot_0_held_the_script_takes_slot_1",
         "test_term_to_the_group_while_waiting_for_the_lock_ends_the_script"]),
    ("the script goes on although it was refused a slot", SCRIPT,
     [(LOCK, LOCK.replace(" || exit $?", ""))],
     C, ["test_the_wait_for_the_lock_has_a_limit",
         "test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone"]),
    ("the note of the script stays", SCRIPT, [("    resources release --pid $$\n", "    :\n")],
     C, ["test_a_run_takes_the_lock_holds_the_floor_and_deletes_its_clone[False]"]),
    ("the clone stays", SCRIPT, [('        rm -rf --one-file-system "$work"\n', "        :\n")],
     C, ["test_a_run_takes_the_lock_holds_the_floor_and_deletes_its_clone[True]",
         f"{LEFT}[False]"]),
    ("the floor stops nothing", SCRIPT,
     [('resources require clean-clone --path "the folder of the clone ($base)=$base" || exit $?',
       'resources require clean-clone --path "the folder of the clone ($base)=$base"')],
     C, ["test_under_the_floor_nothing_is_cloned"]),
    ("the script waits for whoever keeps its output open", SCRIPT,
     [(' 2>/dev/null && [ "$tenths" -gt 0 ]; do', " 2>/dev/null; do")],
     C, [f"{LEFT}[False]", f"{LEFT}[True]", HAND, "test_a_process_left_behind_keeps_neither_slot"]),
    ("a step inherits the files of the slots", SCRIPT, [(CLOSED, "")],
     C, [f"{LEFT}[False]", "test_a_process_left_behind_keeps_neither_slot"]),
    ("the caller's file of a slot is not closed", SCRIPT,
     [('        eval "exec ${number}>&-"\n', "        :\n")], C, [f"{LEFT}[True]", HAND]),
    ("the script asks slot 1 without its floor", SCRIPT, [(" --floor clean-clone \\\n", " \\\n")],
     C, ["test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone"]),
    ("the script is not moved to the processors of its slot", CODE,
     [("    cpus = _pin(slot, 0 if pid is None else pid)\n", "    cpus = []\n")],
     C, ["test_the_script_and_its_gate_run_on_the_processors_of_the_slot"]),
    ("git variables of the caller reach the clone (lesson 98)", SCRIPT,
     [("unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE", "unset GIT_INDEX_FILE"),
      ("VIRTUAL_ENV PYTHONPATH PYTHONHOME GIT_DIR GIT_WORK_TREE\n",
       "VIRTUAL_ENV PYTHONPATH PYTHONHOME\n")],
     C, ["test_git_variables_of_the_caller_reach_no_repository"]),
    ("the script waits its whole wait for the log writer", SCRIPT,
     [('  while kill -0 "$teepid" 2>/dev/null && [', "  while [")],
     C, ["test_a_run_without_a_process_left_behind_does_not_wait"]),
    ("TERM ends the script without its clean-up", SCRIPT, [("trap 'exit 143' TERM\n", "")],
     C, ["test_term_to_the_group_during_the_gate_deletes_the_clone_and_frees_the_lock",
         "test_term_to_the_group_while_waiting_for_the_lock_ends_the_script"]),
    ("the reason is not told when the slots cannot be read", SCRIPT,
     [('slots="$(resources slot-paths)"', 'slots="$(resources slot-paths 2>/dev/null >&2)"')],
     C, ["test_slots_that_cannot_be_read_stop_the_script_with_the_reason"]),

    ("a thread waits a hundred times too long", CODE,
     [("        deadline = time.monotonic() + seconds\n",
       "        deadline = time.monotonic() + seconds * 100\n")],
     R, ["test_a_thread_waits_for_the_lock_without_a_signal"]),
    ("the limit of the wait is read as minutes", CODE,
     [("        return max(0.0, float(text))\n", "        return max(0.0, float(text) * 60)\n")],
     R, ["test_the_wait_has_a_limit",
         "test_with_no_slot_free_in_time_the_job_is_refused"]),
    ("a job waits a hundred times its limit", CODE,
     [("            left = limit - (", "            left = limit * 100 - (")],
     R, ["test_a_wait_ends_at_its_limit_and_not_later[False]",
         "test_a_wait_ends_at_its_limit_and_not_later[True]"]),
    ("a job behind another looks only every 100 s", CODE,
     [("                time.sleep(min(SLOT_POLL_S, left))\n",
       "                time.sleep(min(SLOT_POLL_S * 100, left))\n")],
     R, ["test_a_wait_ends_at_its_limit_and_not_later[True]"]),
    ("the drive the registry names is not taken", CODE,
     [('            return Path(f"{mount}/{letter}"), "registry"\n', "            pass\n")],
     R, ["test_the_host_drive_is_asked_of_windows_when_nobody_names_it"]),
    ("the script waits minutes, not seconds, for its log writer", SCRIPT,
     [("tenths=$((tee_wait * 10))", "tenths=$((tee_wait * 600))")],
     C, ["test_a_process_left_behind_keeps_neither_the_script_nor_the_lock[False]"]),
    ("every test asks Windows for the host drive", CONFTEST,
     [('    monkeypatch.setenv("SPECFIRST_HOST_DRIVE", str(drive))\n', "")],
     R, ["test_no_test_asks_windows_for_the_host_drive"]),
    ("a silent part is stopped at a twelfth of its limit", PARTS,
     [("if now - self.heard <= self.silent_s:", "if now - self.heard <= self.silent_s / 12:")],
     U, [HANGS]),
    ("the limit of a silent part is nine times as long", PARTS,
     [("if now - self.heard <= self.silent_s:", "if now - self.heard <= self.silent_s * 9:")],
     U, [HANGS]),
    ("a process that lost its parent outlives the part", PARTS,
     [("            left = _started_in(self.temporary)\n", "            left = []\n")], U, [HANGS]),
    ("only the part is stopped, not what runs under it", PARTS,
     [("            _kill(resources._tree(self.process.pid))\n",
       "            _kill([self.process.pid])\n")], U, [HANGS]),
    ("the output of a part that failed is left out", PARTS,
     [('.split("\\n") if bad else _sections', '.split("\\n") if False else _sections')],
     U, [HANGS]),
    ("one part at a time", PARTS,
     [("        most = max(1, min(workers, _processors()))\n", "        most = 1\n")],
     U, ["test_parts_run_at_the_same_time"]),
    ("SIGTERM leaves the parts and their folder", PARTS,
     [("    signal.signal(signal.SIGTERM, end)\n", "    pass\n")], U, [f"{STOPPED}[SIGTERM]"]),
    ("a second SIGTERM cuts the clean-up short", PARTS,
     [("        signal.signal(signal.SIGTERM, signal.SIG_IGN)", "        pass")],
     U, [f"{STOPPED}[SIGTERM again and again]"]),
    ("a part goes on when its gate has ended", REPORT,
     [("if os.getppid() != self.runner:", "if False:")], U, [f"{STOPPED}[SIGKILL]"]),
]

# The defects in the length of a limit: run with the limit the tests have. So is every defect
# of HANGS, whose clock goes on after HANG_S even if the part does not hang yet.
REAL = {
    "the alarm comes a hundred times too late",
    "a thread waits a hundred times too long",
    "the limit of the wait is read as minutes",
    "a job waits a hundred times its limit",
    "a job behind another looks only every 100 s",
    "the script waits minutes, not seconds, for its log writer",
    "a silent part is stopped at a twelfth of its limit",
    "the limit of a silent part is nine times as long",
}

BEHIND = "test_a_later_job_does_not_take_a_slot_before_an_older_waiter"
ORDER = "test_waiters_take_the_slots_in_the_order_they_came_and_doctor_lists_them"
SLOW = [
    ("slow: a job stops for 3 s before it asks a slot", CODE,
     [("    try:\n        while True:\n            ahead = queue.ahead()\n",
       "    time.sleep(3)\n    try:\n        while True:\n            ahead = queue.ahead()\n")],
     R, [f"{TWO}[code-code]", f"{TWO}[hand-code]", f"{BOTH}[0]", f"{BOTH}[1]", RESERVE]),
    ("slow: a job stops for 3 s when its ticket is written", CODE,
     [("                trouble = queue.enter()\n",
       "                trouble = queue.enter()\n                time.sleep(3)\n")],
     R, [BEHIND, ORDER]),
    ("slow: the floors of the script take 24 s", CODE,
     [("    if not is_wsl():\n        return None\n    named = ",
       "    time.sleep(24)\n    if not is_wsl():\n        return None\n    named = ")],
     C, ["test_a_process_left_behind_keeps_neither_the_script_nor_the_lock[False]",
         "test_term_to_the_group_during_the_gate_deletes_the_clone_and_frees_the_lock"]),
    # Before its last lines are written: with TEE_S = "1" in the test it fails here.
    ("slow: the log writer stops for 3 s at the end", SCRIPT,
     [("  trap - EXIT\n", "  trap - EXIT\n"
       '  kill -STOP "$teepid"; (sleep 3; kill -CONT "$teepid") </dev/null >/dev/null 2>&1 &\n')],
     C, ["test_a_process_left_behind_keeps_neither_the_script_nor_the_lock[False]"]),
]


def git(folder: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(folder), *args], check=True)


def main() -> int:
    root = repo_root()

    def of_root(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=root, env=git_env(root), check=True,
                              capture_output=True, text=True).stdout.strip()

    head = of_root("rev-parse", "HEAD")
    chosen = [each for each in PLANTED + SLOW if len(sys.argv) < 2 or sys.argv[1] in each[0]]
    assert {each[0] for each in PLANTED} >= REAL
    asked = wrong = 0
    with tempfile.TemporaryDirectory(prefix="ops-3-planted-") as scratch:
        clone = Path(scratch, "clone")
        subprocess.run(["git", "clone", "-q", "--no-checkout", "--no-local",
                        of_root("rev-parse", "--path-format=absolute", "--git-common-dir"),
                        str(clone)], check=True)
        git(clone, "checkout", "-q", "--detach", head)
        as_they_are = {name: (clone / name).read_text(encoding="ascii") for name in (R, C, U)}
        print(f"HEAD {head[:12]}; {len(chosen)} changes", flush=True)
        for what, name, changes, file, tests in chosen:
            slow = what.startswith("slow: ")
            for other, text in as_they_are.items():
                assert text.count("HANG_S = 300.0\n") == 1, other
                if what not in REAL and HANGS not in tests and not slow:
                    text = text.replace("HANG_S = 300.0\n", "HANG_S = 20.0\n")
                (clone / other).write_text(text, encoding="ascii")
            path = clone / name
            whole = path.read_text(encoding="ascii")
            text = whole
            print(f"== {what}" if slow else f"== planted: {what}", flush=True)
            for old, new in changes:
                assert text.count(old) == 1, f"{name}: there {text.count(old)} times: {old}"
                text = text.replace(old, new)
            path.write_text(text, encoding="ascii")
            for test in tests:  # each by itself: every one named must fail, not one of them
                scrap = Path(scratch, "t")
                scrap.mkdir(exist_ok=True)
                began = time.monotonic()
                done = subprocess.run(
                    [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=line",
                     f"--basetemp={scrap / 'pytest'}", f"{file}::{test}"],
                    cwd=clone, capture_output=True, text=True, timeout=900,
                    env=dict(os.environ, PYTHONPATH=str(clone / "src"), TMPDIR=str(scrap),
                             PYTHONDONTWRITEBYTECODE="1"))
                last = done.stdout.rstrip("\n").split("\n")[-1]
                if slow:
                    right, word = done.returncode == 0 and "1 passed" in last, "passes"
                else:
                    right, word = done.returncode == 1 and "1 failed" in last, "caught"
                asked += 1
                wrong += not right
                print(f"{test}: {word if right else 'WRONG: ' + last} "
                      f"({time.monotonic() - began:.0f} s)", flush=True)
            path.write_text(whole, encoding="ascii")
    print(f"{asked} tests asked, {wrong} answered wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
