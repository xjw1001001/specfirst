#!/bin/bash
# Two gate logs of one gate, check by check: the lines only one of them has (read-1b, read-1c).
# Usage: bash docs/reports/read-1b.compare.sh OLD NEW [--show N]
# Reads the two text files and nothing else. Times, temporary folders (of the clone and of
# pytest), free space, memory, the lock file of the heavy slot and the name of the virtual
# environment are masked before the lines are compared. The checks environment, unit tests and ASCII are counted, not shown: they
# print counts and progress that differ from one commit to the next by design.
python3 - "$@" <<'PY'
import difflib
import re
import sys
from pathlib import Path

HEAD = re.compile(r"^== \[\d+/\d+\] ([^:]+)")
MASKS = [
    (re.compile(r"/tmp/specfirst-[A-Za-z0-9]+-[A-Za-z0-9_]+"), "<tmp>"),
    (re.compile(r"/tmp/pytest-of-[a-z]+/pytest-\d+"), "<pytest>"),
    (re.compile(r"seconds: rebuild [\d.]+, full build [\d.]+"), "seconds: <t>"),
    (re.compile(r"\d+(\.\d+)? s( wall| API)?"), "<t>"),
    (re.compile(r"\d+(\.\d+)?s( \(\d+:\d+:\d+\))?"), "<t>"),
    (re.compile(r"\d+(\.\d+)? GB"), "<gb>"),
    (re.compile(r"specfirst-heavy(\.\d)?\.lock"), "<lock>"),
    (re.compile(r"venv-specfirst-\d+"), "<venv>"),
]
QUIET = {"environment", "unit tests", "ASCII"}


def checks(path):
    found, name = {}, None
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        match = HEAD.match(line)
        if match:
            name = match.group(1)
            found[name] = []
        if name is None:
            continue
        for pattern, mask in MASKS:
            line = pattern.sub(mask, line)
        found[name].append(line)
    return found


args = sys.argv[1:]
show = int(args[args.index("--show") + 1]) if "--show" in args else 6
old, new = checks(args[0]), checks(args[1])
print(f"checks: old {len(old)}, new {len(new)}; only old: {sorted(set(old) - set(new))}; "
      f"only new: {sorted(set(new) - set(old))}")
for name in new:
    a, b = old.get(name, []), new[name]
    diff = [line for line in difflib.unified_diff(a, b, n=0, lineterm="")
            if line[:1] in "-+" and not line.startswith(("---", "+++"))]
    minus = [line for line in diff if line.startswith("-")]
    plus = [line for line in diff if line.startswith("+")]
    print(f"{name}: lines old {len(a)}, new {len(b)}; only old {len(minus)}, only new {len(plus)}")
    if name not in QUIET:
        for line in (minus + plus)[:show]:
            print("    " + line[:230])
PY
