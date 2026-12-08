#!/usr/bin/env bash
# ops-1: the pre-push hook in a throwaway clone with a bare remote of its own,
# under the git that runs it: Windows git (from Git Bash) or Linux git (WSL).
#
#   bash docs/reports/ops-1.hook.sh
#
# Nothing in the repository this file is in is changed: core.hooksPath is set
# in the clone only, and the clone and its remote are deleted at the end. The
# clone has no environment of its own. For the steps that need one it gets a
# stand-in home (SPECFIRST_HOME) whose environment is a link to the
# environment of this checkout: the hook is the clone's, the code that scans
# is this checkout's, and they are the same commit.
set -u
# A caller's GIT_DIR or GIT_WORK_TREE (`eval "$(python -m specfirst.paths)"`
# exports them) would send every git command below to the caller's
# repository (lesson 98).
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY \
  GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_NAMESPACE GIT_PREFIX GIT_CONFIG GIT_CONFIG_PARAMETERS
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
distro="${SPECFIRST_WSL_DISTRO:-Ubuntu-24.04}"
# An environment that the calling shell has on its path would be found by the
# hook of the clone too, and the steps "no environment" would not be that.
if [ -n "${VIRTUAL_ENV:-}" ]; then
  PATH="$(printf '%s' "$PATH" | tr ':' '\n' | grep -v -x -F "$VIRTUAL_ENV/bin" | paste -sd: -)"
  unset VIRTUAL_ENV
fi
unset SPECFIRST_HOME

link() { # <stand-in home> <the clone as Linux sees it>
  local real
  real="$(unset SPECFIRST_HOME; cd "$here" && . scripts/env.sh && echo "$SPECFIRST_VENV")"
  [ -x "$real/bin/python" ] || { echo "no environment of this checkout" >&2; return 1; }
  mkdir -p "$1"
  ln -sfn "$real" "$1/venv-$(basename "$2")-$(printf '%s' "$2" | cksum | cut -d' ' -f1)"
}

# Called again in WSL by the run under Windows git (see below).
case "${1:-}" in
  --link) link "$OPS_HOME" "$OPS_CLONE"; exit $? ;;
  --unlink)
    case "$OPS_HOME" in /tmp/ops-hook-home.*) rm -rf -- "$OPS_HOME" ;; esac
    exit 0 ;;
esac

case "$(uname -s)" in
  MINGW* | MSYS* | CYGWIN*) windows=yes ;;
  *) windows=no ;;
esac
W="$(mktemp -d "${TMPDIR:-/tmp}/ops-hook.XXXXXX")" || exit 1

if [ "$windows" = yes ]; then
  shown="$(cygpath -m "$W")"
  source_repo="$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)"
  branch="$(git -C "$here" rev-parse --abbrev-ref HEAD)"
  shared="$(git -C "$here" config --get core.hooksPath || echo '(not set)')"
else
  shown="$W"
  # Under WSL plain git cannot read a worktree that Windows git made.
  in_here() { (cd "$here" && . scripts/env.sh && eval "$(python -m specfirst.paths)" && "$@"); }
  source_repo="$(in_here git rev-parse --path-format=absolute --git-common-dir)"
  branch="$(in_here git rev-parse --abbrev-ref HEAD)"
  shared="$(in_here git config --get core.hooksPath || echo '(not set)')"
fi
[ -n "$source_repo" ] && [ -n "$branch" ] || { echo "no repository found from $here" >&2; exit 1; }

tips() {
  echo "exit $1; remote tip $(git -C "$W/remote.git" rev-parse --short "$2" 2>/dev/null || echo none), local tip $(git rev-parse --short HEAD)"
}

run() {
  git clone -q --bare --single-branch --branch "$branch" "$source_repo" "$W/remote.git" || return 1
  git clone -q --branch "$branch" "$W/remote.git" "$W/clone" || return 1
  cd "$W/clone" || return 1
  git config user.name Test
  git config user.email test@example.invalid
  echo "git: $(git --version), $(uname -s | cut -d- -f1); clone at $(git rev-parse --short HEAD) on $branch"
  echo "core.hooksPath in the repository of this file: $shared"

  if [ "$windows" = no ]; then
    echo
    echo "== 0. make hooks without an environment fails and sets nothing"
    make hooks
    echo "exit $?; core.hooksPath: $(git config --get core.hooksPath || echo '(not set)')"
  fi

  echo
  echo "== 1. no environment for this checkout: the push is stopped"
  git config core.hooksPath scripts/hooks
  echo "a clean line" > hook-demo.md
  git add hook-demo.md
  git commit -q -m "a clean commit"
  git push origin "$branch"
  tips $? "$branch"
  git config --unset core.hooksPath

  # From here the clone has an environment: the stand-in home.
  if [ "$windows" = yes ]; then
    export OPS_HOME="/tmp/ops-hook-home.$$"
    OPS_CLONE="$(cygpath -w "$W/clone")"
    export OPS_CLONE
    WSLENV="OPS_CLONE/p:OPS_HOME" MSYS2_ENV_CONV_EXCL="OPS_HOME" MSYS_NO_PATHCONV=1 \
      wsl.exe -d "$distro" --cd "$(cygpath -m "$here")" -- bash docs/reports/ops-1.hook.sh --link \
      || return 1
    export SPECFIRST_HOME="$OPS_HOME" WSLENV="SPECFIRST_HOME" MSYS2_ENV_CONV_EXCL="SPECFIRST_HOME"
    echo
    echo "== 2. core.hooksPath set as make hooks sets it (Git Bash has no make)"
    git config core.hooksPath scripts/hooks
    echo "core.hooksPath = $(git config --get core.hooksPath)"
  else
    link "$W/home" "$W/clone" || return 1
    export SPECFIRST_HOME="$W/home"
    echo
    echo "== 2. make hooks"
    make hooks
    echo "exit $?"
  fi

  echo
  echo "== 3. a clean commit goes out"
  git push origin "$branch"
  tips $? "$branch"

  echo
  echo "== 4. a commit with a planted home folder is stopped"
  printf 'built in /%s/%s/specfirst/build\n' "home" "alice" > hook-demo.md
  git commit -q -am "a planted path"
  git push origin "$branch"
  tips $? "$branch"

  echo
  echo "== 5. the path taken out in a later commit: the earlier commit is still stopped"
  echo "a clean line again" > hook-demo.md
  git commit -q -am "the path taken out"
  git push origin "$branch"
  tips $? "$branch"

  echo
  echo "== 6. a new branch with no remote tip: only its own commit is scanned"
  git checkout -q -b track/demo-new "origin/$branch"
  echo "another clean line" > hook-demo-2.md
  git add hook-demo-2.md
  git commit -q -m "a clean commit on a new branch"
  git push origin track/demo-new
  tips $? track/demo-new

  echo
  echo "== 7. a commit with a planted token is stopped, and the token is not printed"
  git checkout -q -b track/demo-token "origin/$branch"
  printf 'key = "%s%s"\n' "ghp_" "$(printf 'A%.0s' $(seq 36))" > hook-demo-3.md
  git add hook-demo-3.md
  git commit -q -m "a planted token"
  git push origin track/demo-token
  tips $? track/demo-token

  echo
  echo "== 8. --no-verify skips the hook: the planted path of step 4 goes out (CI is then the check)"
  git checkout -q "$branch"
  git push -q --no-verify origin "$branch"
  tips $? "$branch"
}

run 2>&1 | sed -e "s#$shown#<scratch>#g" -e "s#$W#<scratch>#g"
cd "$here" || exit 1
if [ "$windows" = yes ]; then
  OPS_HOME="/tmp/ops-hook-home.$$" WSLENV="OPS_HOME" MSYS2_ENV_CONV_EXCL="OPS_HOME" MSYS_NO_PATHCONV=1 \
    wsl.exe -d "$distro" --cd "$(cygpath -m "$here")" -- bash docs/reports/ops-1.hook.sh --unlink
fi
case "$W" in */ops-hook.*) rm -rf -- "$W" ;; esac
