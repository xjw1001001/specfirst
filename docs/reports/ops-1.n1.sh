#!/usr/bin/env bash
# ops-1, review finding N1 of clone-cleanup, before and after: a step of
# scripts/clean_clone_gate.sh leaves a process behind that keeps the output
# open (here `sleep 30`), and a caller reads the output through a pipe.
#
#   bash docs/reports/ops-1.n1.sh [the commit whose script is "before"]
#
# Run under Linux or WSL with the environment of this checkout. The
# repository the script clones is a stand-in (an install and a gate that only
# print), so a run takes seconds and is no heavy job; the lock is a file of
# this run, never the lock of the machine.
set -u
# A caller's GIT_DIR or GIT_WORK_TREE (`eval "$(python -m specfirst.paths)"`
# exports them) would send every git command below to the caller's
# repository (lesson 98).
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY \
  GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_NAMESPACE GIT_PREFIX GIT_CONFIG GIT_CONFIG_PARAMETERS
before="${1:-ba9e1bb}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
W="$(mktemp -d "${TMPDIR:-/tmp}/ops-n1.XXXXXX")" || exit 1
mkdir -p "$W/old/scripts" "$W/new/scripts" "$W/clones" "$W/lock"
in_here() { (cd "$here" && . scripts/env.sh && eval "$(python -m specfirst.paths)" && "$@"); }
in_here git show "$before:scripts/clean_clone_gate.sh" > "$W/old/scripts/clean_clone_gate.sh" || exit 1
cp "$here/scripts/clean_clone_gate.sh" "$W/new/scripts/"
ln -s "$here/src" "$W/new/src"

export GIT_AUTHOR_NAME=Test GIT_AUTHOR_EMAIL=test@example.invalid
export GIT_COMMITTER_NAME=Test GIT_COMMITTER_EMAIL=test@example.invalid
R="$W/repository"
mkdir -p "$R/env" "$R/scripts"
git -C "$R" init -q -b main
cat > "$R/env/install.sh" <<'EOF'
sleep 30 &
echo $! > "$OPS_LEFT_BEHIND"
echo "stand-in install; left behind: sleep 30"
EOF
cat > "$R/scripts/env.sh" <<'EOF'
specfirst() {
  case "$1" in
    fetch) echo "stand-in fetch" ;;
    gate) mkdir -p "build/gates/$2"; echo "GATE $2: PASS" | tee "build/gates/$2/gate.log" ;;
  esac
}
EOF
git -C "$R" add .
git -C "$R" commit -q -m "stand-in"
commit="$(git -C "$R" rev-parse HEAD)"
export TMPDIR="$W/clones" SPECFIRST_HEAVY_LOCK="$W/lock/heavy.lock" OPS_LEFT_BEHIND="$W/left-behind.pid"
unset SPECFIRST_TEE_WAIT SPECFIRST_FLOORS SPECFIRST_KEEP_CLONE

for which in old new; do
  case "$which" in
    old) echo "== the script of $before" ;;
    new) echo "== the script of this checkout ($(in_here git rev-parse --short HEAD))" ;;
  esac
  began="$(date +%s.%N)"
  bash "$W/$which/scripts/clean_clone_gate.sh" demo "$R" "$commit" 2>&1 | tail -n 2 \
    | sed -e "s#$W#<scratch>#g"
  code="${PIPESTATUS[0]}"
  ended="$(date +%s.%N)"
  awk -v a="$began" -v b="$ended" -v c="$code" -v w="$which" \
    'BEGIN { printf "%s script: exit %s; %.1f s until the reader of its output saw the end\n", w, c, b - a }'
  left="$(cat "$OPS_LEFT_BEHIND")"
  if kill -0 "$left" 2>/dev/null; then
    echo "the process left behind still runs"
    kill -KILL "$left"
  else
    echo "the process left behind has ended"
  fi
  if flock -n "$SPECFIRST_HEAVY_LOCK" true; then echo "the lock is free"; else echo "the lock is HELD"; fi
  grep -h "log writer" "$W/$which/build/gates/demo/clean-clone.log" || echo "(no line about the log writer in the log)"
  echo
done
case "$W" in */ops-n1.*) rm -rf -- "$W" ;; esac
