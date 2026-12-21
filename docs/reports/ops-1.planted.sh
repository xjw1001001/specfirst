#!/usr/bin/env bash
# ops-1 and its amendments, rule R5 on the code itself: break one thing at a
# time in a throwaway clone of this checkout's HEAD and run the tests that
# must then fail.
#
#   bash docs/reports/ops-1.planted.sh
#
# Run under Linux or WSL. The tests are a few files of the unit tests, run
# with the Python environment of this checkout on the source of the clone;
# nothing in this checkout is changed, and the clone is deleted at the end.
set -u
# A caller's GIT_DIR or GIT_WORK_TREE (`eval "$(python -m specfirst.paths)"`
# exports them) would send every git command below to the caller's
# repository (lesson 98).
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY \
  GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_NAMESPACE GIT_PREFIX GIT_CONFIG GIT_CONFIG_PARAMETERS
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
in_here() { (cd "$here" && . scripts/env.sh && eval "$(python -m specfirst.paths)" && "$@"); }
W="$(mktemp -d "${TMPDIR:-/tmp}/ops-planted.XXXXXX")" || exit 1
source_repo="$(in_here git rev-parse --path-format=absolute --git-common-dir)"
head="$(in_here git rev-parse HEAD)"
git clone -q "$source_repo" "$W/clone" || exit 1
cd "$W/clone" || exit 1
git checkout -q --detach "$head" || exit 1
python="$(cd "$here" && . scripts/env.sh && command -v python)"
echo "clone at $(git rev-parse --short HEAD); python: $("$python" --version)"

T=tests/unit
tests() {
  PYTHONPATH="$W/clone/src" PYTHONDONTWRITEBYTECODE=1 "$python" -m pytest -p no:cacheprovider \
    -q "$@" 2>&1 | tail -n 1
}

mutate() { # <file> <old text> <new text>: the old text must be there exactly once
  python3 - "$1" "$2" "$3" <<'EOF'
import sys
from pathlib import Path

path, old, new = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
text = path.read_text(encoding="ascii")
if text.count(old) != 1:
    sys.exit(f"{path}: the text to break is there {text.count(old)} times, not once")
path.write_bytes(text.replace(old, new).encode("ascii"))
EOF
}

not_caught=0
planted() { # <what is broken> <file> <old> <new> <tests...>
  local what="$1" file="$2" old="$3" new="$4" line
  shift 4
  echo
  echo "== planted: $what"
  mutate "$file" "$old" "$new" || { not_caught=$((not_caught + 1)); return; }
  line="$(tests "$@")"
  echo "$line"
  case "$line" in
    *failed*) echo "caught" ;;
    *) echo "NOT caught"; not_caught=$((not_caught + 1)) ;;
  esac
  git checkout -q -- .
}

ALL="$T/test_resources.py $T/test_gate_progress.py $T/test_clean_clone.py $T/test_pushcheck.py $T/test_ops_gate.py
  $T/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs
  $T/test_gen_gate.py::test_runs_of_core_are_counted_by_the_processors_of_the_slot"
echo
echo "== nothing planted: $ALL"
# shellcheck disable=SC2086
tests $ALL

planted "a job under its floor is not refused (issue #54)" \
  src/specfirst/resources.py $'    if problems:\n        raise Refused(f"refused: {job}: "' \
  $'    if False:\n        raise Refused(f"refused: {job}: "' \
  "$T/test_resources.py::test_a_planted_small_statvfs_refuses_the_job" \
  "$T/test_resources.py::test_a_refused_job_does_no_work" \
  "$T/test_resources.py::test_core_refuses_to_run_under_its_memory_floor" \
  "$T/test_clean_clone.py::test_under_the_floor_nothing_is_cloned"

planted "the heavy lock is reported as taken and never taken (issue #54)" \
  src/specfirst/resources.py $'            if not _flock_now(fd):\n                continue\n' \
  $'            if False:\n                continue\n' \
  "$T/test_resources.py::test_of_two_heavy_jobs_the_second_waits_then_runs" \
  "$T/test_clean_clone.py::test_a_second_job_waits_for_the_lock_then_runs"

planted "no line when a check starts (issue #54)" \
  src/specfirst/gates.py $'            ctx.progress(**at, result="started")\n' $'            pass\n' \
  "$T/test_gate_progress.py::test_a_run_that_is_killed_names_the_check_it_stopped_in"

planted "the scan reads every commit of the branch, not only what the push sends (issue #49)" \
  src/specfirst/pushcheck.py \
  'return rev_list(git, local, "--not", *known, bound)' \
  'return rev_list(git, local)' \
  "$T/test_pushcheck.py::test_the_same_path_already_on_the_remote_does_not_fail_after_a_rebase" \
  "$T/test_pushcheck.py::test_a_new_branch_with_no_remote_tip_scans_only_its_own_commits" \
  "$T/test_pushcheck.py::test_a_merge_of_main_is_not_held_to_what_main_published"

planted "a push to an address is bounded by no remote-tracking ref (review finding F8)" \
  src/specfirst/pushcheck.py $'        bound = "--remotes"\n' $'        pass\n' \
  "$T/test_pushcheck.py::test_a_push_to_an_address_is_bounded_by_every_remote_tracking_ref"

planted "a home folder with a name is no finding (issue #49)" \
  src/specfirst/pushcheck.py '    for match in HOST_PATH.finditer(line):' '    for match in ():' \
  "$T/test_pushcheck.py::test_a_planted_host_path_in_a_new_commit_is_found" \
  "$T/test_pushcheck.py::test_the_hook_stops_a_push_with_a_planted_path_and_lets_a_clean_one_through"

planted "the user folder is found in one spelling of its case only (review finding F1)" \
  src/specfirst/pushcheck.py '(?i:users){_SEP}|(?:/mnt)?/[A-Za-z]/(?i:users)/' \
  'Users{_SEP}|(?:/mnt)?/[A-Za-z]/Users/' \
  "$T/test_pushcheck.py::test_a_home_folder_with_a_name_is_a_host_path"

planted "the tests keep the git variables of their caller (lesson 98)" \
  tests/conftest.py $'for _name in GIT_LOCATION:\n' $'for _name in ():\n' \
  "$T/test_ops_gate.py::test_a_test_run_never_writes_into_the_repository_that_git_variables_name"

planted "the hook lets every push through (issue #49)" \
  scripts/hooks/pre-push 'exec python -m specfirst.pushcheck hook "$@"' 'exit 0' \
  "$T/test_pushcheck.py::test_the_hook_stops_a_push_with_a_planted_path_and_lets_a_clean_one_through"

planted "the CI job reads no commits of a push (issue #49)" \
  src/specfirst/pushcheck.py $'    if event_name != "push":\n        return None' \
  $'    if True:\n        return None' \
  "$T/test_pushcheck.py::test_ci_fails_on_the_planted_path_when_the_hook_was_skipped"

planted "the log writer is not ended after the wait (review finding N1)" \
  scripts/clean_clone_gate.sh $'    kill -KILL "$teepid" 2>/dev/null\n' $'    :\n' \
  "$T/test_clean_clone.py::test_a_process_left_behind_keeps_neither_the_script_nor_the_lock"

planted "a step keeps the descriptors of the slots (review finding N1, the lock)" \
  scripts/clean_clone_gate.sh $'      eval "exec ${fd}<&-"\n' $'      :\n' \
  "$T/test_clean_clone.py::test_a_process_left_behind_keeps_neither_the_script_nor_the_lock" \
  "$T/test_clean_clone.py::test_a_process_left_behind_keeps_neither_slot"

# The amendment of ADR-034: two slots, the reserve, the processors, the lock of CORE.

planted "slot 1 is never asked (amendment, item 2)" \
  src/specfirst/resources.py $'        for slot, fd in enumerate(fds):\n' \
  $'        for slot, fd in enumerate(fds[:1]):\n' \
  "$T/test_resources.py::test_with_slot_0_held_a_second_job_takes_slot_1_at_once" \
  "$T/test_resources.py::test_the_gate_check_passes_in_slot_1" \
  "$T/test_clean_clone.py::test_with_slot_0_held_the_script_takes_slot_1"

planted "the script hands over the descriptor of slot 0 only (amendment, item 5)" \
  scripts/clean_clone_gate.sh '  fdargs+=(--fd "$fd")' \
  '  [ "${#fdargs[@]}" -gt 0 ] || fdargs+=(--fd "$fd")' \
  "$T/test_clean_clone.py::test_with_slot_0_held_the_script_takes_slot_1"

planted "a job waiting on slot 0 never asks slot 1 again (amendment, item 2)" \
  src/specfirst/resources.py \
  'elif _flock_within(fds[0], min(SLOT_POLL_S, left)):' \
  'elif _flock_within(fds[0], left):' \
  "$T/test_resources.py::test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed[1]"

planted "slot 1 is kept under the reserve (amendment, item 3)" \
  src/specfirst/resources.py $'            why = _slot_memory(slot, floor_of) if slot > 0 else None\n' \
  $'            why = None\n' \
  "$T/test_resources.py::test_under_the_reserve_slot_1_is_let_go_and_the_job_waits_for_slot_0"

planted "a wrapper of slot 1 is not seen (amendment, item 5)" \
  src/specfirst/resources.py $'    for slot, path in enumerate(locks):\n' \
  $'    for slot, path in enumerate(locks[:1]):\n' \
  "$T/test_resources.py::test_a_job_under_a_wrapper_of_slot_1_takes_no_slot"

planted "a job stays on the processors it had (amendment, item 4)" \
  src/specfirst/resources.py $'    cpus = _pin(slot, 0 if pid is None else pid)\n' \
  $'    cpus: list[int] = []\n' \
  "$T/test_resources.py::test_a_job_runs_on_the_processors_of_its_slot" \
  "$T/test_clean_clone.py::test_the_script_and_its_gate_run_on_the_processors_of_the_slot"

planted "the processors are not given back with the slot (amendment, item 4)" \
  src/specfirst/resources.py $'            os.sched_setaffinity(0, held.cpus_before)\n' $'            pass\n' \
  "$T/test_resources.py::test_in_one_process_the_processors_come_back_when_the_slot_goes"

planted "the lock of CORE locks nothing (amendment, item 6)" \
  src/specfirst/resources.py \
  'held = _exclusive(job, core_lock_file(), out, wait_s, "CORE lock", quiet_held=True)' \
  'held = Held(core_lock_file(), None, None, None)' \
  "$T/test_resources.py::test_two_runs_of_core_never_overlap" \
  "$T/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs"

planted "a run of CORE takes no lock (amendment, item 6)" \
  src/specfirst/cdisccore.py 'with resources.core_lock(f"CDISC CORE on {out.name}"):' \
  'with open(os.devnull):' \
  "$T/test_resources.py::test_a_run_of_core_holds_the_core_lock"

planted "the CORE step of a gate takes no lock (amendment, item 6)" \
  src/specfirst/gen/gate.py 'with resources.core_lock("the CORE step of a gate", out):' \
  'with open(os.devnull):' \
  "$T/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs"

planted "a slot the clean-clone script holds is reported free (lesson 126)" \
  src/specfirst/resources.py \
  '    if _locks_pid(lock) is not None or _keeper(lock) is not None:' \
  '    if _locks_pid(lock) is not None:' \
  "$T/test_resources.py::test_a_lock_kept_after_its_taker_ended_is_held"

planted "doctor names slot 0 only (amendment, item 7)" \
  src/specfirst/resources.py $'    for slot, lock in enumerate(locks):\n' \
  $'    for slot, lock in enumerate(locks[:1]):\n' \
  "$T/test_resources.py::test_the_report_gives_numbers_and_a_line_per_slot_and_for_core"

# Review pass 3 of the amendment (docs/reports/ops-1.review.md, G2 and G5).
planted "slot 1 asks the reserve but not the floor of the job (amendment, item 3)" \
  src/specfirst/resources.py \
  '    base = floor(floor_of)[0].memory_gb if floor_of in FLOORS else 0.0' \
  '    base = 0.0' \
  "$T/test_resources.py::test_slot_1_asks_the_floor_of_the_job_and_4_gb_more" \
  "$T/test_clean_clone.py::test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone"

planted "the reserve of slot 1 is 0.4 GB, not 4 (amendment, item 3)" \
  src/specfirst/resources.py $'SLOT_RESERVE_GB = 4.0\n' $'SLOT_RESERVE_GB = 0.4\n' \
  "$T/test_resources.py::test_slot_1_asks_the_floor_of_the_job_and_4_gb_more"

planted "gate and build ask slot 1 without their floor (amendment, item 3)" \
  src/specfirst/cli.py \
  '        with resources.heavy(f"{job} {name}", checkout=root.name, floor_of=job):' \
  '        with resources.heavy(f"{job} {name}", checkout=root.name):' \
  "$T/test_resources.py::test_slot_1_asks_the_floor_of_the_job_and_4_gb_more"

planted "the script asks slot 1 without the floor of a clean clone (amendment, item 3)" \
  scripts/clean_clone_gate.sh '--pid $$ --floor clean-clone \' '--pid $$ \' \
  "$T/test_clean_clone.py::test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone"

planted "the script closes an inherited descriptor of slot 0 only (review G2 b)" \
  scripts/clean_clone_gate.sh \
  $'    for lockfile in "${lockfiles[@]}"; do\n      if [ "$link" -ef "$lockfile" ]; then' \
  $'    for lockfile in "${lockfiles[@]:0:1}"; do\n      if [ "$link" -ef "$lockfile" ]; then' \
  "$T/test_clean_clone.py::test_the_script_wrapped_by_hand_in_slot_1_leaves_no_slot_behind"

planted "a refusal says slot 1 is free, not why it was let go (review G5 b)" \
  src/specfirst/resources.py \
  'f"after {spent}; {_states(locks, short)}{queued}")' \
  'f"after {spent}; {_states(locks)}{queued}")' \
  "$T/test_resources.py::test_slot_1_asks_the_floor_of_the_job_and_4_gb_more"

planted "the reserve and the floor are read only when slot 1 is asked (review G5 c)" \
  src/specfirst/resources.py $'    locks = _settings(job, floor_of)\n' \
  $'    locks = slot_files()\n' \
  "$T/test_resources.py::test_a_reserve_or_floor_that_cannot_be_read_refuses_the_job_at_once"

planted "the helper pins itself, not the script's shell (review G1)" \
  src/specfirst/resources.py '    cpus = _pin(slot, 0 if pid is None else pid)' \
  '    cpus = _pin(slot, 0)' \
  "$T/test_clean_clone.py::test_the_script_and_its_gate_run_on_the_processors_of_the_slot"

planted "the script drops the reason the slots cannot be read (review G5 a)" \
  scripts/clean_clone_gate.sh '"slot-paths): ${slots:-no output}" >&2' '"slot-paths)" >&2' \
  "$T/test_clean_clone.py::test_slots_that_cannot_be_read_stop_the_script_with_the_reason"

# The second amendment of ADR-034: four slots, CORE by the slot's processors, the waiters by
# hand, cancel.
planted "the slots are two again (second amendment, item 1)" \
  src/specfirst/resources.py $'SLOTS = 4\n' $'SLOTS = 2\n' \
  "$T/test_resources.py::test_the_slots_are_the_lock_and_a_numbered_file_beside_it" \
  "$T/test_resources.py::test_the_report_gives_numbers_and_a_line_per_slot_and_for_core"

planted "the runs of CORE are counted by the machine's processors (second amendment, item 3)" \
  src/specfirst/gen/gate.py \
  '        processors = (len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity")' \
  '        processors = (os.cpu_count() or 1 if hasattr(os, "sched_getaffinity")' \
  "$T/test_gen_gate.py::test_runs_of_core_are_counted_by_the_processors_of_the_slot"

planted "a waiter by hand is not named (second amendment, item 4)" \
  src/specfirst/resources.py $'        if on_file and not holding:\n' $'        if False:\n' \
  "$T/test_resources.py::test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not"

planted "a job of the code is named as a waiter by hand (second amendment, item 4)" \
  src/specfirst/resources.py $'        if _comm(pid, proc) != "flock":\n' \
  $'        if _comm(pid, proc) is None:\n' \
  "$T/test_resources.py::test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not"

planted "the waiting line does not say who comes first (second amendment, item 4)" \
  src/specfirst/resources.py $'        waiting = len(waiting_by_hand(lock)) if slot > 0 else 0\n' \
  $'        waiting = 0\n' \
  "$T/test_resources.py::test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not"

planted "a job of the code that waits leaves no note (second amendment, item 5)" \
  src/specfirst/resources.py $'        error = _write_note(self.path, self.note)\n' \
  $'        error = None\n' \
  "$T/test_resources.py::test_cancel_stops_a_waiting_job_of_this_checkout_and_says_so"

planted "cancel stops a job of another checkout (second amendment, item 5)" \
  src/specfirst/resources.py \
  '        if mine is None or not recorded or Path(recorded) != Path(mine):' \
  '        if mine is None:' \
  "$T/test_resources.py::test_cancel_stops_only_its_own_job_and_by_its_exact_name"

planted "cancel takes the name as a pattern (second amendment, item 5)" \
  src/specfirst/resources.py $'        if note.get("job") != job:\n' \
  $'        if job not in note.get("job", ""):\n' \
  "$T/test_resources.py::test_cancel_stops_only_its_own_job_and_by_its_exact_name"

planted "cancel stops a holder without --holder (second amendment, item 5)" \
  src/specfirst/resources.py $'        if holds and not holder:\n' $'        if False:\n' \
  "$T/test_resources.py::test_cancel_stops_a_holder_only_with_holder"

planted "cancel stops a process whose pid was used again (second amendment, item 5)" \
  src/specfirst/resources.py \
  $'        if process_start(pid) != start:\n' $'        if False:\n' \
  "$T/test_resources.py::test_cancel_stops_no_process_but_the_one_recorded"

planted "cancel stops the job's process only, not those under it (second amendment, item 5)" \
  src/specfirst/resources.py $'        for member in _tree(pid):\n' $'        for member in [pid]:\n' \
  "$T/test_resources.py::test_cancel_stops_a_holder_only_with_holder"

# Review pass 4 of the second amendment.
planted "slots 2 and 3 run on the processors of slot 1 (review J6)" \
  src/specfirst/resources.py $'    cpus = slot_cpus(slot)\n    if not cpus:\n        return []\n' \
  $'    cpus = slot_cpus(min(slot, 1))\n    if not cpus:\n        return []\n' \
  "$T/test_resources.py::test_slots_2_and_3_run_on_processors_8_to_15"

planted "a job of the code that took its slot leaves its waiting note (review J2)" \
  src/specfirst/resources.py $'    finally:\n        queue.leave()\n' \
  $'    finally:\n        pass\n' \
  "$T/test_resources.py::test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not"

planted "cancel keeps a note whose pid is another process's now (review J2)" \
  src/specfirst/resources.py \
  $'            _forget(path, pid)\n            out(f"not stopped: {name}: the process is not the one' \
  $'            out(f"not stopped: {name}: the process is not the one' \
  "$T/test_resources.py::test_cancel_stops_no_process_but_the_one_recorded"

planted "cancel calls a note with no checkout a job of another checkout (review J3 a)" \
  src/specfirst/resources.py $'                   else "its checkout is not recorded" if not recorded\n' \
  $'                   else "a job of another checkout" if not recorded\n' \
  "$T/test_resources.py::test_cancel_stops_only_its_own_job_and_by_its_exact_name"

planted "a job of hold names no checkout (review J3 c)" \
  src/specfirst/resources.py \
  $'        with heavy(args.job, checkout=here.name if here is not None else None,\n' \
  $'        with heavy(args.job, checkout=None,\n' \
  "$T/test_resources.py::test_of_two_heavy_jobs_the_second_waits_then_runs"

# The base session's request of 2026-12-10: the test of free_bytes holds the folder asked.
planted "free_bytes asks the path itself, not the nearest folder that exists (lesson 158)" \
  src/specfirst/resources.py $'    while not probe.exists() and probe != probe.parent:\n' \
  $'    while False:\n' \
  "$T/test_resources.py::test_free_bytes_asks_the_nearest_folder_that_exists"

# K2 of review pass 5: the memory a test plants for a process it starts (SPECFIRST_MEMINFO).
K2_SLOT="$T/test_clean_clone.py::test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone"
K2_READ="$T/test_resources.py::test_a_planted_memory_is_read_and_named"
K2_NONE="$T/test_resources.py::test_a_planted_memory_that_gives_no_number_refuses_the_job_at_once"
planted "SPECFIRST_MEMINFO is not read: memory is the machine's (K2)" \
  src/specfirst/resources.py $'    path, note = memory_source()\n    try:\n' \
  $'    path, note = _MEMINFO, ""\n    try:\n' \
  "$K2_SLOT" "$K2_READ"
planted "slot 1's message does not say the memory was planted (K2)" \
  src/specfirst/resources.py $'available{memory_source()[1]}, {_floor_gb(needed)} needed "\n' \
  $'available, {_floor_gb(needed)} needed "\n' \
  "$K2_SLOT" "$K2_READ"
planted "a planted memory file that cannot be read gives the machine's memory, or none (K2)" \
  src/specfirst/resources.py $'        if note:\n            raise Refused(f"SPECFIRST_MEMINFO: cannot read' \
  $'        if False:\n            raise Refused(f"SPECFIRST_MEMINFO: cannot read' \
  "$K2_NONE"
planted "a planted memory file without MemAvailable leaves memory unchecked (K2)" \
  src/specfirst/resources.py $'        if note and found is None:\n' $'        if False:\n' \
  "$K2_NONE"
planted "slot 1's memory is not read when the job starts, but with the slot taken (K2)" \
  src/specfirst/resources.py \
  $'            available_memory()  # a file SPECFIRST_MEMINFO names that gives no number\n' \
  $'' \
  "$K2_NONE"
planted "doctor fails on a planted memory that gives no number (K2)" \
  src/specfirst/resources.py $'    except Refused as error:  # doctor never fails on the numbers\n' \
  $'    except OSError as error:  # doctor never fails on the numbers\n' \
  "$K2_NONE"
# Review pass 6: L1 (a file that is not ASCII) and L2 (`hold` names a planted memory).
planted "a planted memory file that is not ASCII crashes the job and doctor (L1 of pass 6)" \
  src/specfirst/resources.py $'    except UnicodeDecodeError:\n        if note:\n' \
  $'    except UnicodeDecodeError:\n        if False:\n' \
  "$K2_NONE"
planted "a slot taken does not say the memory was planted (L2 of pass 6)" \
  src/specfirst/resources.py $'        [f"memory from {planted}{note}"] if note else [])' \
  $'        [] if note else [])' \
  "$K2_READ"

# The third amendment of ADR-034 (ops-2): the waiters take the slots in the order they came.
Q="$T/test_resources.py"
planted "a waiter asks the slots while an older ticket lives (third amendment, item 2)" \
  src/specfirst/resources.py $'            if not ahead:\n                slot = ask()\n' \
  $'            if True:\n                slot = ask()\n' \
  "$Q::test_a_later_job_does_not_take_a_slot_before_an_older_waiter"
planted "a job that finds a slot free and no waiter waits in the queue first (item 3)" \
  src/specfirst/resources.py $'            if not ahead:\n                slot = ask()\n' \
  $'            if not ahead and queue.path is not None:\n                slot = ask()\n' \
  "$Q::test_a_free_slot_with_no_waiter_is_taken_at_once_and_no_ticket_written"
planted "the ticket of a zombie holds up the queue (item 4)" \
  src/specfirst/resources.py $'    if not fields or fields[0] in ("Z", "X"):\n' \
  $'    if not fields:\n' \
  "$Q::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[zombie]"
planted "a ticket whose pid is another process's now holds up the queue (item 4)" \
  src/specfirst/resources.py \
  $'    return start is None or (len(fields) > 19 and fields[19] == str(start))\n' \
  $'    return True\n' \
  "$Q::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[pid used again]"
planted "a ticket that is not live is passed over but kept (item 4)" \
  src/specfirst/resources.py $'        elif remove:\n' $'        elif False:\n' \
  "$Q::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[ended]"
planted "a ticket removed while its job waits is not written again (item 4)" \
  src/specfirst/resources.py $'            self._write()  # removed while the job waits' \
  $'            pass  # removed while the job waits' \
  "$Q::test_a_waiter_whose_ticket_is_removed_writes_it_again"
planted "the ticket of the script's helper names the helper for cancel (item 1)" \
  src/specfirst/resources.py $'                             _Queue(holder, job, checkout))\n' \
  $'                             _Queue(os.getpid(), job, checkout))\n' \
  "$Q::test_the_helper_of_the_script_waits_in_the_queue_for_the_script"
planted "doctor lists no waiter (item 5)" \
  src/specfirst/resources.py $'    return lines + queue_report()\n' $'    return lines\n' \
  "$Q::test_waiters_take_the_slots_in_the_order_they_came_and_doctor_lists_them"
planted "the waiting line names no one ahead (item 5)" \
  src/specfirst/resources.py $'                if ahead:\n                    out(f"heavy lock queue: ' \
  $'                if False:\n                    out(f"heavy lock queue: ' \
  "$Q::test_a_later_job_does_not_take_a_slot_before_an_older_waiter" \
  "$Q::test_waiters_take_the_slots_in_the_order_they_came_and_doctor_lists_them"
planted "the refusal at the limit names no one ahead (item 5)" \
  src/specfirst/resources.py '                queued = f"; {_jobs(len(ahead))} of the code ahead' \
  '                queued = "" and f"; {_jobs(len(ahead))} of the code ahead' \
  "$Q::test_a_waiter_refused_at_the_limit_says_who_is_ahead_and_removes_its_ticket"
# Review pass 1 of the third amendment.
# Since review R1 of pass 2 the start check would refuse an unreadable ticket too (it records
# no start), so the plant lets an unreadable one past it as well (review S1 of pass 3).
planted "a ticket that cannot be read is live by its pid alone (review Q3)" \
  src/specfirst/resources.py \
  $'        if note is not None and (recorded or not started_known) \\\n                and _waits(pid, start if recorded else None, proc):\n            live.append(Ticket(int(match.group(1)), pid, path, note))\n' \
  $'        if (note is None or recorded or not started_known) \\\n                and _waits(pid, start if recorded else None, proc):\n            live.append(Ticket(int(match.group(1)), pid, path, note or {"pid": pid}))\n' \
  "$Q::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[unreadable]"
planted "a job that cannot write its ticket says nothing (review Q4)" \
  src/specfirst/resources.py $'                if trouble is not None:\n' $'                if False:\n' \
  "$Q::test_a_waiter_that_cannot_write_its_ticket_says_so_and_waits_without_a_place"
# Review pass 2 of the third amendment.
planted "a ticket that records no start is live by its pid alone (review R1)" \
  src/specfirst/resources.py $'        if note is not None and (recorded or not started_known) \\\n' \
  $'        if note is not None \\\n' \
  "$Q::test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody[no start]"
planted "a ticket is written without the start of its process (base's check after pass 2)" \
  src/specfirst/resources.py \
  $'        if self.note.get("waiter_start") is None and Path("/proc").is_dir():\n' \
  $'        if False:\n' \
  "$Q::test_no_ticket_is_written_without_the_start_of_its_process"

echo
echo "planted defects not caught: $not_caught"
cd "$here" || exit 1
case "$W" in */ops-planted.*) rm -rf -- "$W" ;; esac
[ "$not_caught" -eq 0 ]
