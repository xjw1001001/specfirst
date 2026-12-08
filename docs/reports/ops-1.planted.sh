#!/usr/bin/env bash
# ops-1, rule R5 on the code itself: break one thing at a time in a throwaway
# clone of this checkout's HEAD and run the tests that must then fail.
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

ALL="$T/test_resources.py $T/test_gate_progress.py $T/test_clean_clone.py $T/test_pushcheck.py $T/test_ops_gate.py"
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
  src/specfirst/resources.py $'        if not _flock_now(fd):\n' $'        if False:\n' \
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

planted "a step keeps the descriptor of the lock (review finding N1, the lock)" \
  scripts/clean_clone_gate.sh '"$@" {lockfd}>&-' '"$@"' \
  "$T/test_clean_clone.py::test_a_process_left_behind_keeps_neither_the_script_nor_the_lock"

echo
echo "planted defects not caught: $not_caught"
cd "$here" || exit 1
case "$W" in */ops-planted.*) rm -rf -- "$W" ;; esac
[ "$not_caught" -eq 0 ]
