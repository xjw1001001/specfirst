#!/usr/bin/env bash
# Run a gate the way PLAN.md section 13 asks for it: on a clean clone, with
# a fresh install and a fresh fetch.
#
# Usage: scripts/clean_clone_gate.sh <wp> [<repository> [<commit or branch>]]
#
# The default is this checkout's repository at its current HEAD commit, so
# commit first: uncommitted changes are not in the clone. The clone goes to
# a new folder under ${TMPDIR:-/tmp}. Nothing of this checkout's environment
# is reused: the Python environment, the R library and the fetch cache of
# the clone are created under the same new folder, wherever that folder is.
# The gate runs with --clean, so it fails if the clone has uncommitted
# changes. Everything printed is also written to
# build/gates/<wp>/clean-clone.log here.
#
# The clone with its environment and cache takes about 5 GB. When the script
# ends, whether the gate passed, failed or was stopped by HUP, INT or TERM
# (sent to the script or to its process group), the gate's own folder of the
# clone (build/gates/<wp>/: gate.log and what the gate keeps there) is copied
# to build/gates/<wp>/clone/ here, and the new folder is deleted.
# SPECFIRST_KEEP_CLONE=1 keeps it. A signal sent to the script alone acts
# after the step in progress, which can be the whole gate. KILL, or the end
# of the WSL instance, leaves the folder until /tmp is cleared at the next
# start. Under WSL that start can be days away while sessions keep the
# instance running (docs/lessons.md, lessons 39 and 73).
#
# Before the clone is made the script takes a slot of the heavy-job lock of
# the machine and holds the machine to the floor of a clean-clone gate: free
# disk in the folder of the clone and on the host drive of the WSL disk, and
# available memory (specfirst.resources, issue #54). Slot 0 is
# /run/lock/specfirst-heavy.lock, slot 1 /run/lock/specfirst-heavy.1.lock;
# slot 1 is taken only with the floor of memory and a reserve of 4 GB, and
# the script then runs on the processors of its slot (0-3, 4-7; the amendment
# of ADR-034). A caller that wraps the script in `flock` on a slot already
# holds it: no slot is taken. Under a floor, or when no slot is free within
# SPECFIRST_HEAVY_WAIT seconds (default 6 hours), the script exits 75 and has
# cloned nothing. SPECFIRST_HEAVY_LOCK names another file for slot 0,
# SPECFIRST_HEAVY_SLOTS another number of slots and SPECFIRST_FLOORS other
# floors; they also reach the gate in the clone.
#
# When it ends the script waits for its log writer for at most
# SPECFIRST_TEE_WAIT seconds (default 10): a process that a step left behind
# and that keeps the output open does not keep the script. No step inherits
# an open file of a slot, so such a process does not keep a slot either.
set -uo pipefail
# A caller's GIT_DIR or GIT_WORK_TREE (`eval "$(python -m specfirst.paths)"`
# exports them) must not reach the clone, its install or its gate: a test's
# `git init` there would write into the caller's repository (lesson 98).
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY \
  GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_NAMESPACE GIT_PREFIX GIT_CONFIG GIT_CONFIG_PARAMETERS

wp="${1:-}"
if [ -z "$wp" ]; then
  echo "usage: scripts/clean_clone_gate.sh <wp> [<repository> [<commit or branch>]]" >&2
  exit 2
fi
# The name becomes a folder here that the script writes and deletes in, and
# the argument of `specfirst gate` (a leading - would be an option).
case "$wp" in
  .* | -* | *[!A-Za-z0-9._-]*)
    echo "not a work package name: $wp" >&2
    exit 2
    ;;
esac
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly wp here

# git in this checkout, whatever SPECFIRST_ROOT the caller has set. It also
# works in a worktree that the other operating system's git made (see
# specfirst.paths.git_env).
in_checkout() {
  (
    cd "$here" || exit 1
    eval "$(SPECFIRST_ROOT="$here" PYTHONPATH="$here/src" python3 -m specfirst.paths)" || exit 1
    git "$@"
  )
}
repository="${2:-$(in_checkout rev-parse --path-format=absolute --git-common-dir)}"
ref="${3:-$(in_checkout rev-parse HEAD)}"
if [ -z "$repository" ] || [ -z "$ref" ]; then
  echo "cannot find the repository or the commit of $here" >&2
  exit 2
fi

# The folder that holds the new folder: absolute, and read once (a relative
# TMPDIR is taken from the caller's folder).
base="$(cd "${TMPDIR:-/tmp}" 2>/dev/null && pwd -P)" || {
  echo "cannot use the folder ${TMPDIR:-/tmp}" >&2
  exit 2
}
readonly base

# How long the end of the script waits for its log writer, in seconds.
tee_wait="${SPECFIRST_TEE_WAIT:-10}"
case "$tee_wait" in
  "" | *[!0-9]*)
    echo "SPECFIRST_TEE_WAIT is not a number of seconds: $tee_wait" >&2
    exit 2
    ;;
esac
readonly tee_wait

# specfirst.resources of this checkout, with the system Python: the floors and
# the heavy-job lock are asked before any environment exists.
resources() {
  PYTHONPATH="$here/src" PYTHONDONTWRITEBYTECODE=1 python3 -m specfirst.resources "$@"
}
slots="$(resources slot-paths)" && [ -n "$slots" ] || {
  echo "cannot find the slots of the heavy-job lock (python3 -m specfirst.resources" \
    "slot-paths): ${slots:-no output}" >&2
  exit 2
}
mapfile -t lockfiles <<<"$slots"
readonly lockfiles
unset slots
# A caller that wrapped this script in flock(1) handed down its open lock
# file. Close it here: the wrapper keeps the slot until this script ends, and
# no process a step leaves behind can keep the slot after that.
for link in /proc/$$/fd/*; do
  number="${link##*/}"
  if [ "$number" -gt 2 ] 2>/dev/null; then
    for lockfile in "${lockfiles[@]}"; do
      if [ "$link" -ef "$lockfile" ]; then
        eval "exec ${number}>&-"
        break
      fi
    done
  fi
done
unset link number lockfile

mkdir -p "$here/build/gates/$wp"
rm -rf "$here/build/gates/$wp/clone"
log="$here/build/gates/$wp/clean-clone.log"
# tee ignores the signals that stop the script, and with -p it keeps writing
# the log when the caller's output closes: the lines of finish reach the log.
# It appends to a log made empty here, so that finish can add a line itself.
: >"$log"
exec > >(trap '' HUP INT TERM; exec tee -p -a "$log") 2>&1
teepid=$!
readonly teepid

keep="${SPECFIRST_KEEP_CLONE:-0}"
readonly keep
work=""
clone=""
lockfds=()

# Runs once, however the script ends. A signal ends the script through exit,
# so that this runs then too: bash runs it after the command in progress.
# A second signal is ignored while it runs.
finish() {
  local code=$?
  trap '' HUP INT TERM PIPE
  trap - EXIT
  cd "$here" || cd / || true
  if [ -n "$clone" ] && [ -d "$clone/build/gates/$wp" ]; then
    if cp -r "$clone/build/gates/$wp" "$here/build/gates/$wp/clone"; then
      echo "copied: the clone's build/gates/$wp/ to build/gates/$wp/clone/ here"
    fi
  fi
  if [ -z "$work" ]; then
    :
  elif [ "$keep" = 1 ]; then
    echo "clone kept (SPECFIRST_KEEP_CLONE=1): $work"
  else
    case "$work" in
      "$base"/specfirst-clean-??????)
        rm -rf --one-file-system "$work"
        if [ -e "$work" ]; then
          echo "clone NOT deleted: $work"
        else
          echo "clone deleted: $work"
        fi
        ;;
      *)
        echo "clone NOT deleted (not a folder of this script): $work"
        ;;
    esac
  fi
  # The slot goes back before the wait for tee.
  if [ "${#lockfds[@]}" -gt 0 ]; then
    resources release --pid $$
    for fd in "${lockfds[@]}"; do
      eval "exec ${fd}>&-"
    done
  fi
  # tee writes the last lines before the caller can read the log. It ends
  # when every writer has closed the output. A process that a step left
  # behind can keep it open: wait for tee for tee_wait seconds, not longer
  # (review N1 of clone-cleanup). bash has taken tee's exit when kill -0 fails.
  # After the wait tee is stopped: it alone holds the caller's output, and a
  # caller that reads this script through a pipe would wait for it.
  exec >&- 2>&-
  local tenths=$((tee_wait * 10))
  while kill -0 "$teepid" 2>/dev/null && [ "$tenths" -gt 0 ]; do
    sleep 0.1
    tenths=$((tenths - 1))
  done
  if kill -0 "$teepid" 2>/dev/null; then
    kill -KILL "$teepid" 2>/dev/null
    echo "log writer stopped after $tee_wait s: a process that a step left" \
      "behind keeps the output open" >>"$log"
  fi
  exit "$code"
}
trap finish EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

echo "clean clone gate $wp"
# A slot first, then the floors: what is free is measured when the job can
# start, not while another heavy job runs. One open file per slot, in their
# order; the lock goes on the one of the slot taken, and this shell keeps it.
fdargs=()
for lockfile in "${lockfiles[@]}"; do
  : >>"$lockfile" 2>/dev/null
  exec {fd}<"$lockfile" || {
    echo "cannot open the heavy-job lock $lockfile"
    exit 2
  }
  lockfds+=("$fd")
  fdargs+=(--fd "$fd")
done
readonly lockfds
resources lock "${fdargs[@]}" --job "clean-clone $wp" --pid $$ --floor clean-clone \
  --checkout "$(basename "$here")" || exit $?
unset fdargs lockfile fd
resources require clean-clone --path "the folder of the clone ($base)=$base" || exit $?

work="$(mktemp -d "$base/specfirst-clean-XXXXXX")" || exit 2
clone="$work/specfirst"
readonly work clone

# Nothing from the calling environment may leak into the clone.
for name in $(env | sed -n 's/^\(PIP_[A-Za-z0-9_]*\)=.*/\1/p'); do
  unset "$name"
done
unset SPECFIRST_CACHE _SPECFIRST_OWNS_CACHE SPECFIRST_VENV SPECFIRST_ROOT SPECFIRST_R_LIBS
unset SPECFIRST_CORE SPECFIRST_CORE_URL SPECFIRST_REWRITES
unset R_LIBS_USER VIRTUAL_ENV PYTHONPATH PYTHONHOME GIT_DIR GIT_WORK_TREE
unset SPECFIRST_KEEP_CLONE
export SPECFIRST_HOME="$work/env"

# A step does not inherit the open file of any slot. It runs in a subshell
# that closes them: a step can be a shell function (specfirst of env.sh).
step() {
  echo
  echo "\$ $*"
  (
    for fd in "${lockfds[@]}"; do
      eval "exec ${fd}<&-"
    done
    "$@"
  )
  local code=$?
  if [ "$code" -ne 0 ]; then
    echo "clean clone gate $wp: FAIL ('$*' exited $code; clone: $clone)"
    exit "$code"
  fi
}

echo "repository: $repository"
echo "commit:     $ref"
echo "clone:      $clone"
echo "environment and cache: $SPECFIRST_HOME"
step git clone --quiet --no-local "$repository" "$clone"
step git -C "$clone" checkout --quiet --detach "$ref"
step git -C "$clone" log -1 --format='%H %s'
cd "$clone" || exit 1
step bash env/install.sh
# shellcheck disable=SC1091
. scripts/env.sh
step specfirst fetch
step specfirst gate "$wp" --clean
echo
echo "clean clone gate $wp: PASS (clone: $clone)"
echo "The log is in build/gates/$wp/ here; the clone is deleted now unless"
echo "SPECFIRST_KEEP_CLONE=1 (docs/lessons.md, lesson 73)."
