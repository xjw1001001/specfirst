#!/usr/bin/env bash
# ops-2, mixed versions (ADR-034, third amendment): until every track has merged main, jobs
# of the code before the amendment (old: src/specfirst/resources.py of 7e8b40e) and after it
# (new: this checkout) share the slots. Here two old and two new jobs wait for two slots of
# the script's own (never the machine's), each holding its slot for 2 seconds once it has it.
# Expected: every job runs and ends (no deadlock, no lost slot); the new jobs take the slots
# in the order they came among themselves; doctor's lines show the new waiters in the queue
# and the old ones apart.
#
#   bash docs/reports/ops-2.mixed.sh
#
# Run under Linux or WSL with the system Python; nothing in this checkout is changed.
set -u
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY \
  GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_NAMESPACE GIT_PREFIX GIT_CONFIG GIT_CONFIG_PARAMETERS
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
W="$(mktemp -d "${TMPDIR:-/tmp}/ops-mixed.XXXXXX")" || exit 1
pids=()
cleanup() { # however the script ends: the slots let go, the jobs ended, the folder removed
  local status=$?
  : > "$W/go" 2>/dev/null
  for pid in "${pids[@]}"; do  # the subshell of new() or old(), and its python3 job
    pkill -P "$pid" 2>/dev/null
    kill "$pid" 2>/dev/null
  done
  wait 2>/dev/null
  case "$W" in */ops-mixed.*) rm -rf -- "$W" ;; esac
  exit "$status"
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
mkdir -p "$W/old/specfirst" "$W/locks" || exit 1
: > "$W/old/specfirst/__init__.py"
(cd "$here" && . scripts/env.sh >/dev/null && eval "$(python -m specfirst.paths)" &&
  git show 7e8b40e:src/specfirst/resources.py) > "$W/old/specfirst/resources.py" || exit 1

export SPECFIRST_HEAVY_LOCK="$W/locks/heavy.lock" SPECFIRST_HEAVY_SLOTS=2 SPECFIRST_HEAVY_PIN=0 \
  SPECFIRST_SLOT_RESERVE=0 SPECFIRST_HEAVY_WAIT=120 PYTHONDONTWRITEBYTECODE=1
new() { PYTHONPATH="$here/src" python3 -m specfirst.resources "$@"; }
old() { PYTHONPATH="$W/old" python3 -m specfirst.resources "$@"; }
took="$W/took"

: > "$W/locks/heavy.lock"
: > "$W/locks/heavy.1.lock"
flock "$W/locks/heavy.lock" sh -c "while [ ! -e '$W/go' ]; do sleep 0.05; done" &
flock "$W/locks/heavy.1.lock" sh -c "while [ ! -e '$W/go' ]; do sleep 0.05; done" &
sleep 0.5

for job in new:N1 old:O1 new:N2 old:O2; do
  code="${job%%:*}" name="${job#*:}"
  "$code" hold "$name" -- sh -c "echo $name >> '$took'; sleep 2" > "$W/$name.out" 2>&1 &
  pids+=("$!")
  sleep 1
done
echo "== doctor's lines of the waiters (new code), both slots held by hand:"
new report | grep '^heavy lock \(queue\|waiting\)' | sed "s#$W#<tmp>#g"
echo "== both slots let go"
: > "$W/go"
codes=()
for pid in "${pids[@]}"; do
  wait "$pid"
  codes+=("$?")
done
echo "== the order the slots were taken: $(tr '\n' ' ' < "$took")"
echo "== exit codes (N1 O1 N2 O2): ${codes[*]}"
left="$(find "$W/locks/specfirst-waiting" -name 'q-*.json' 2>/dev/null | wc -l)"
echo "== tickets left: $left"
ok=1
[ "${codes[*]}" = "0 0 0 0" ] || ok=0
[ "$(wc -l < "$took")" -eq 4 ] || ok=0
[ "$left" -eq 0 ] || ok=0
first_new="$(grep -n '^N' "$took" | head -n 1 | cut -d: -f2)"
[ "$first_new" = "N1" ] || ok=0
echo "== $([ "$ok" -eq 1 ] && echo "PASS: every job ran and ended, N1 before N2" || echo FAIL)"
[ "$ok" -eq 1 ]
