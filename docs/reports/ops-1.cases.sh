#!/usr/bin/env bash
# The amendment of ADR-034: one planted case each for items 3, 5 and 6, with
# the assertion each test fails on (section 9.5 of docs/reports/ops-1.md).
# The same defects as in ops-1.planted.sh, which prints only the count.
#
#   flock /run/lock/specfirst-heavy.1.lock taskset -c 4-7 bash docs/reports/ops-1.cases.sh
#
# Run under Linux or WSL, inside a slot of the heavy lock. A throwaway clone
# of this checkout's HEAD is broken one defect at a time; nothing in this
# checkout is changed, and the clone is deleted at the end.
set -u
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY \
  GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_NAMESPACE GIT_PREFIX GIT_CONFIG GIT_CONFIG_PARAMETERS \
  SPECFIRST_HEAVY_LOCK
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
in_here() { (cd "$here" && . scripts/env.sh && eval "$(python -m specfirst.paths)" && "$@"); }
W="$(mktemp -d "${TMPDIR:-/tmp}/ops-cases.XXXXXX")" || exit 1
source_repo="$(in_here git rev-parse --path-format=absolute --git-common-dir)"
head="$(in_here git rev-parse HEAD)"
git clone -q "$source_repo" "$W/clone" || exit 1
cd "$W/clone" || exit 1
git checkout -q --detach "$head" || exit 1
python="$(cd "$here" && . scripts/env.sh && command -v python)"
echo "clone at $(git rev-parse --short HEAD)"

T=tests/unit
R3="$T/test_resources.py::test_under_the_reserve_slot_1_is_let_go_and_the_job_waits_for_slot_0"
R5="$T/test_resources.py::test_a_job_under_a_wrapper_of_slot_1_takes_no_slot"
R6="$T/test_resources.py::test_two_runs_of_core_never_overlap"
G6="$T/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs"

tests() { # the assertion lines of each failure and the count; paths of the clone cut
  PYTHONPATH="$W/clone/src" PYTHONDONTWRITEBYTECODE=1 timeout 600 "$python" -m pytest \
    -p no:cacheprovider -q --tb=short "$@" 2>&1 |
    grep -E '^(E  |_____| *(passed|failed)|[0-9]+ (passed|failed))' | cut -c1-160 |
    sed "s|$W/clone/||g"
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

case_of() { # <what> <file> <old> <new> <tests...>
  local what="$1" file="$2" old="$3" new="$4"
  shift 4
  echo
  echo "== $what"
  mutate "$file" "$old" "$new" || return
  git diff --unified=0 -- "$file" | grep -E '^[-+] '
  tests "$@"
  git checkout -q -- .
}

echo
echo "== nothing planted"
tests "$R3" "$R5" "$R6" "$G6"

case_of "item 3: slot 1 is kept under the reserve" \
  src/specfirst/resources.py $'            why = _slot_memory(slot, floor_of) if slot > 0 else None\n' \
  $'            why = None\n' "$R3"

case_of "item 5: a wrapper of slot 1 is not seen" \
  src/specfirst/resources.py $'    for slot, path in enumerate(locks):\n' \
  $'    for slot, path in enumerate(locks[:1]):\n' "$R5"

case_of "item 6: the lock of CORE locks nothing" \
  src/specfirst/resources.py \
  'held = _exclusive(job, core_lock_file(), out, wait_s, "CORE lock", quiet_held=True)' \
  'held = Held(core_lock_file(), None, None, None)' "$R6" "$G6"

cd "$here" || exit 1
case "$W" in */ops-cases.*) rm -rf -- "$W" ;; esac
