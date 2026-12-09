#!/usr/bin/env bash
# The amendment of ADR-034, rule R5: the new tests on the code before them,
# then the affected test files on the code of this checkout.
#
#   flock /run/lock/specfirst-heavy.1.lock taskset -c 4-7 bash docs/reports/ops-1.r5.sh
#
# Run under Linux or WSL, inside a slot of the heavy lock. Part 1 clones this
# checkout's repository at c523570 (main before the change) into a throwaway
# folder, copies the new test files in and runs the 24 new tests on that
# code: each must fail. Part 2 runs the affected files on this checkout: all
# must pass. Each pytest runs under `timeout`, and tests/conftest.py bounds
# every wait in a test to 120 s (lesson 125). Nothing here is changed.
set -u
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY \
  GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_NAMESPACE GIT_PREFIX GIT_CONFIG GIT_CONFIG_PARAMETERS \
  SPECFIRST_HEAVY_LOCK
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
in_here() { (cd "$here" && . scripts/env.sh && eval "$(python -m specfirst.paths)" && "$@"); }
python="$(cd "$here" && . scripts/env.sh && command -v python)"
source_repo="$(in_here git rev-parse --path-format=absolute --git-common-dir)"
R=tests/unit/test_resources.py
C=tests/unit/test_clean_clone.py
NEW=(
  "$R::test_the_slots_are_the_lock_and_a_numbered_file_beside_it"
  "$R::test_with_slot_0_held_a_second_job_takes_slot_1_at_once"
  "$R::test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed"
  "$R::test_under_the_reserve_slot_1_is_let_go_and_the_job_waits_for_slot_0"
  "$R::test_a_job_under_a_wrapper_of_slot_1_takes_no_slot"
  "$R::test_with_no_slot_free_in_time_the_job_is_refused"
  "$R::test_a_job_runs_on_the_processors_of_its_slot"
  "$R::test_in_one_process_the_processors_come_back_when_the_slot_goes"
  "$R::test_two_runs_of_core_never_overlap"
  "$R::test_a_run_of_core_holds_the_core_lock"
  "$R::test_the_gate_check_passes_in_slot_1"
  "$R::test_the_report_gives_numbers_and_a_line_per_slot_and_for_core"
  "$R::test_a_lock_kept_after_its_taker_ended_is_held"
  "$R::test_slot_1_asks_the_floor_of_the_job_and_4_gb_more"
  "$R::test_a_reserve_or_floor_that_cannot_be_read_refuses_the_job_at_once"
  "$C::test_with_slot_0_held_the_script_takes_slot_1"
  "$C::test_a_process_left_behind_keeps_neither_slot"
  "$C::test_the_script_and_its_gate_run_on_the_processors_of_the_slot"
  "$C::test_the_script_wrapped_by_hand_in_slot_1_leaves_no_slot_behind"
  "$C::test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone"
  "$C::test_slots_that_cannot_be_read_stop_the_script_with_the_reason"
  "tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs"
)
W="$(mktemp -d "${TMPDIR:-/tmp}/ops-before.XXXXXX")" || exit 1
git clone -q --no-local "$source_repo" "$W/clone" || exit 1
cd "$W/clone" || exit 1
git checkout -q --detach c523570 || exit 1
for f in tests/conftest.py $R $C tests/unit/test_gen_gate.py; do cp "$here/$f" "$f"; done
echo "== 1. clone at $(git rev-parse --short HEAD) with the new tests; $("$python" --version)"
PYTHONPATH="$W/clone/src" PYTHONDONTWRITEBYTECODE=1 timeout 1500 "$python" -m pytest \
  -p no:cacheprovider -q -rf "${NEW[@]}" 2>&1 | grep -E "^FAILED|^ERROR|passed|failed|error"
cd / && case "$W" in */ops-before.*) rm -rf -- "$W" ;; esac
cd "$here" || exit 1
echo "== 2. the code of this checkout, $(in_here git rev-parse --short HEAD)"
. scripts/env.sh
PYTHONDONTWRITEBYTECODE=1 timeout 1500 python -m pytest -p no:cacheprovider -q -rfs \
  tests/unit/test_resources.py tests/unit/test_clean_clone.py tests/unit/test_ops_gate.py \
  tests/unit/test_gate_progress.py tests/unit/test_cdisccore.py \
  "tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs" \
  2>&1 | tail -n 2
