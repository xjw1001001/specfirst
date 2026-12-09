#!/usr/bin/env bash
# ops-1, for `make hooks`: does core.hooksPath scripts/hooks, set once in the
# repository's common config, run each linked worktree's own hook under
# Windows git, and what does a worktree whose branch has no hook do?
#
#   bash docs/reports/ops-1.hooks-worktrees.sh     (Git Bash, Windows git)
#
# Nothing in the repository this file is in is changed. A scratch clone and a
# bare scratch remote borrow its objects (--shared: nothing is written
# there); `origin` of the clone is set to the scratch remote, and the URL a
# push uses (`get-url --push`) is checked before every push (lesson 150;
# review J7 of pass 4). The scratch folder is deleted on any exit. The
# setting is made in the clone's own config, and two linked worktrees are
# added to the clone: one at this checkout's HEAD (it
# has scripts/hooks/pre-push), one at the commit before the hook was added
# (859570a^). Neither has an environment, so a hook that runs stops the push
# with its line "no specfirst environment".
set -u
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
case "$(uname -s)" in
  MINGW* | MSYS* | CYGWIN*) ;;
  *) echo "run this under Git Bash: it shows what Windows git does" >&2; exit 2 ;;
esac
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
src="$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)" || exit 1
head="$(git -C "$here" rev-parse HEAD)"
before="$(git -C "$here" rev-parse 859570a^)" || exit 1
W="$(mktemp -d "${TMPDIR:-/tmp}/ops-hooks.XXXXXX")" || exit 1
R="$(cygpath -m "$W")/remote.git"
cleanup() {
  cd / || return
  case "$W" in */ops-hooks.*) rm -rf -- "$W" ;; esac
}
trap cleanup EXIT
trap 'exit 130' INT TERM HUP
show() { sed "s#$(cygpath -m "$W")#<scratch>#g; s#$W#<scratch>#g"; }

run() {
  git clone -q --bare --shared "$src" "$W/remote.git" || return 1
  git clone -q --shared --no-checkout "$src" "$W/clone" || return 1
  cd "$W/clone" || return 1
  git remote set-url origin "$R"
  git config user.name Test
  git config user.email test@example.invalid
  git config core.hooksPath scripts/hooks
  echo "git: $(git --version); core.hooksPath in the scratch clone: $(git config --get core.hooksPath)"
  echo "core.hooksPath in the repository of this file: $(git -C "$here" config --get core.hooksPath || echo '(not set)')"
  git worktree add -q -b demo-hook "$W/wt-hook" "$head" || return 1
  git worktree add -q -b demo-nohook "$W/wt-nohook" "$before" || return 1
  local wt
  for wt in wt-hook wt-nohook; do
    cd "$W/$wt" || return 1
    echo
    echo "== $wt at $(git rev-parse --short HEAD): scripts/hooks/pre-push $([ -f scripts/hooks/pre-push ] && echo present || echo absent)"
    echo demo > hook-demo.md && git add hook-demo.md && git commit -q -m demo || return 1
    [ "$(git remote get-url --push origin)" = "$R" ] || { echo "origin is not the scratch remote" >&2; return 1; }
    git push origin "HEAD:refs/heads/$wt" 2>&1 | show
    echo "exit ${PIPESTATUS[0]}"
    echo "-- the same from a subfolder (docs/)"
    (cd docs && git push origin "HEAD:refs/heads/$wt-sub" 2>&1 | show; echo "exit ${PIPESTATUS[0]}")
  done
}

run
