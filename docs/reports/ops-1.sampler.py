"""Light sampler of the heavy-job lock's holder (read only; the amendment of ADR-034).

usage: python3 docs/reports/ops-1.sampler.py LOCKFILE SECONDS INTERVAL OUTDIR

Every INTERVAL seconds it reads /proc/locks for the flock lock on LOCKFILE,
takes the holder's process tree (the holder and its descendants), and
records the sum of RSS and of PSS of that tree, MemAvailable, swap in use,
the load average and the processors busy in the whole machine. It writes
samples.csv and, at the end or on SIGTERM, summary.txt with the peaks per
holder and the lowest MemAvailable. It takes no lock and starts nothing.
GB is 1000^3 bytes, as in specfirst.resources (the first hour sampled was
printed in GiB under the label GB; docs/lessons.md, lesson 110).

/proc/locks leaves out a lock whose taker has ended, and its waiters: the
lock of the clean-clone script, which `resources lock --fd N` takes for it.
Then the holder is read from fdinfo (the lowest pid whose open file carries
the lock), and the waiters are not counted (lesson 112).
"""
import os
import signal
import sys
import time
from pathlib import Path

lock, outdir = Path(sys.argv[1]), Path(sys.argv[4])
seconds, interval = float(sys.argv[2]), float(sys.argv[3])
outdir.mkdir(parents=True, exist_ok=True)
PAGE = os.sysconf("SC_PAGE_SIZE")
_st = os.stat(lock)
KEY = f"{os.major(_st.st_dev):02x}:{os.minor(_st.st_dev):02x}:{_st.st_ino}"


def read(path):
    try:
        with open(path, "rb") as f:
            return f.read().decode("ascii", "replace")
    except OSError:
        return ""


def keeper():
    """The lowest pid whose open file carries the lock (fdinfo shows granted locks only)."""
    for pid in sorted(int(entry) for entry in os.listdir("/proc") if entry.isdigit()):
        try:
            names = os.listdir(f"/proc/{pid}/fdinfo")
        except OSError:
            continue
        for name in names:
            for line in read(f"/proc/{pid}/fdinfo/{name}").splitlines():
                parts = line.split()
                if parts[:1] == ["lock:"] and "FLOCK" in parts and KEY in parts:
                    return pid
    return None


def holders():
    held, waiting = [], 0
    for line in read("/proc/locks").splitlines():
        parts = line.split()
        if "FLOCK" not in parts or KEY not in parts:
            continue
        i = parts.index(KEY)
        try:
            pid = int(parts[i - 1])
        except (IndexError, ValueError):
            continue
        if "->" in parts:
            waiting += 1
        else:
            held.append(pid)
    if not held:
        found = keeper()
        if found is not None:
            held.append(found)
    return held, waiting


def processes():
    parent = {}
    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue
        stat = read(f"/proc/{entry}/stat")
        if not stat:
            continue
        rest = stat[stat.rfind(")") + 2:].split()
        parent[int(entry)] = int(rest[1])
    return parent


def tree(root, parent):
    children = {}
    for pid, ppid in parent.items():
        children.setdefault(ppid, []).append(pid)
    out, todo = [], [root]
    while todo:
        pid = todo.pop()
        if pid in out:
            continue
        out.append(pid)
        todo.extend(children.get(pid, []))
    return out


def rss_pss(pid):
    statm = read(f"/proc/{pid}/statm").split()
    rss = int(statm[1]) * PAGE if len(statm) > 1 else 0
    pss = 0
    for line in read(f"/proc/{pid}/smaps_rollup").splitlines():
        if line.startswith("Pss:"):
            pss = int(line.split()[1]) * 1024
            break
    return rss, pss


def name(pid):
    cmd = read(f"/proc/{pid}/cmdline").replace("\0", " ").strip()
    words = [w.rsplit("/", 1)[-1] if w.startswith("/") else w for w in cmd.split()]
    return " ".join(words)[:120]


def meminfo():
    info = {}
    for line in read("/proc/meminfo").splitlines():
        key, _, value = line.partition(":")
        info[key] = int(value.split()[0]) * 1024
    return info


def cpu_ticks():
    fields = [int(x) for x in read("/proc/stat").splitlines()[0].split()[1:]]
    idle = fields[3] + fields[4]
    return sum(fields), idle


ncpu = os.cpu_count() or 1
GB = 1000 ** 3  # every figure below is printed with " GB" beside it, and this is that GB
UNITS = "units: GB = 1000^3 bytes, as specfirst.resources counts them (lesson 110)"
peaks = {}  # holder name -> dict
low = {"avail": None, "at": "", "holder": ""}
stop = False


def end(*_):
    global stop
    stop = True


signal.signal(signal.SIGTERM, end)
csv = open(outdir / "samples.csv", "w")
(outdir / "units.txt").write_text(UNITS + " (the columns that end in _gb)\n")
csv.write("utc,holder_pid,holder,waiting,procs,tree_rss_gb,tree_pss_gb,mem_available_gb,"
          "swap_used_gb,load1,busy_cpus,core_runs,core_pss_gb\n")
began = time.time()
prev = cpu_ticks()
samples = 0
while not stop and time.time() - began < seconds:
    time.sleep(interval)
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    held, waiting = holders()
    parent = processes()
    info = meminfo()
    avail = info.get("MemAvailable", 0)
    swap = info.get("SwapTotal", 0) - info.get("SwapFree", 0)
    load1 = float(read("/proc/loadavg").split()[0])
    total, idle = cpu_ticks()
    busy = ncpu * (1 - (idle - prev[1]) / max(1, total - prev[0]))
    prev = (total, idle)
    root = held[0] if held else 0
    members = tree(root, parent) if root else []
    names = {pid: name(pid) for pid in members}
    job = names.get(root, "")
    for want in (lambda n: n.startswith("bash scripts/clean_clone_gate.sh"),
                 lambda n: "clean_clone_gate.sh" in n and not n.startswith("bash -c"),
                 lambda n: "specfirst gate " in n, lambda n: "specfirst build " in n,
                 lambda n: "specfirst.resources hold" in n):
        found = [names[p] for p in members if want(names[p])]
        if found:
            job = found[0]
            break
    label = f"{root} {job}".replace('"', "'") if root else "(free)"
    rss = pss = 0
    top = []
    each = {}
    for pid in members:
        r, p = rss_pss(pid)
        rss += r
        pss += p
        each[pid] = p
        top.append((p, r, pid))
    # CDISC CORE: the `core.py validate` processes and their workers.
    core_roots = [p for p in members if "core.py validate" in names[p]
                  and "core.py validate" not in names.get(parent.get(p, 0), "")]
    core_pids = {q for r in core_roots for q in tree(r, parent)}
    core_pss = sum(each.get(q, 0) for q in core_pids)
    samples += 1
    csv.write(f"{now},{root},\"{label}\",{waiting},{len(members)},{rss / GB:.2f},{pss / GB:.2f},"
              f"{avail / GB:.2f},{swap / GB:.2f},{load1:.2f},{busy:.1f},{len(core_roots)},"
              f"{core_pss / GB:.2f}\n")
    csv.flush()
    if low["avail"] is None or avail < low["avail"]:
        low = {"avail": avail, "at": now, "holder": label, "pss": pss}
    if root:
        peak = peaks.setdefault(label, {"pss": 0, "rss": 0, "first": now, "procs": 0, "busy": 0.0,
                                        "core": 0, "core_runs": 0})
        peak["last"] = now
        peak["busy"] = max(peak["busy"], busy)
        if core_pss > peak["core"]:
            peak.update(core=core_pss, core_runs=len(core_roots))
        if pss > peak["pss"]:
            top.sort(reverse=True)
            peak.update(pss=pss, rss=rss, at=now, procs=len(members), avail=avail,
                        top=[(name(pid), p / GB, r / GB) for p, r, pid in top[:6]])

with open(outdir / "summary.txt", "w") as out:
    out.write(f"{UNITS}\n")
    out.write(f"samples: {samples}, every {interval:g} s, from "
              f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(began))}; {ncpu} processors, "
              f"MemTotal {meminfo().get('MemTotal', 0) / GB:.2f} GB\n")
    if low["avail"] is not None:
        out.write(f"lowest MemAvailable: {low['avail'] / GB:.2f} GB at {low['at']} "
                  f"(holder: {low['holder']}; its tree PSS {low.get('pss', 0) / GB:.2f} GB)\n")
    for label, peak in sorted(peaks.items(), key=lambda kv: kv[1]["first"]):
        out.write(f"\nholder: {label}\n  seen {peak['first']} to {peak.get('last')}\n"
                  f"  peak tree PSS {peak['pss'] / GB:.2f} GB (RSS {peak['rss'] / GB:.2f} GB, "
                  f"{peak['procs']} processes) at {peak.get('at')}, MemAvailable then "
                  f"{peak.get('avail', 0) / GB:.2f} GB; most processors busy {peak['busy']:.1f}\n"
                  f"  peak PSS of CDISC CORE {peak['core'] / GB:.2f} GB ({peak['core_runs']} runs "
                  f"at once then)\n")
        for cmd, p, r in peak.get("top", []):
            out.write(f"    PSS {p:.2f} GB  RSS {r:.2f} GB  {cmd}\n")
print((outdir / "summary.txt").read_text())
