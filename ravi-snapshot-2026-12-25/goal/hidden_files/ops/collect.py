#!/usr/bin/env python3
"""Append one resource + progress sample to history.jsonl.

Usage: python3 collect.py [--live-seconds 5]
Reads plan.json and workers.json beside this file (the scheduled run refreshes them first).
"""
import json, os, sys, time, glob

OPS = os.path.dirname(os.path.abspath(__file__))
HIST = os.path.join(OPS, "history.jsonl")
STATE = os.path.join(OPS, "collect_state.json")
BUDGET_CORES = 1.5
MEM_BUDGET = 6 * 1024 ** 3
HZ = os.sysconf("SC_CLK_TCK")
WATCH = ("blender", "ffmpeg", "python", "ffprobe")


def render_processes(procs):
    """Blender render processes only (lesson Dec 25 02:29): an ffmpeg check,
    encode or loudness test is CPU load, never a render."""
    return [p for p in procs if str(p.get("comm", "")).startswith("blender")]


def blender_render_count(sample):
    """Render count for a history sample. New samples carry blender_renders;
    old samples counted ffmpeg too, so recount their stored procs."""
    if not sample:
        return 0
    if sample.get("blender_renders") is not None:
        return sample["blender_renders"]
    if sample.get("procs") is not None:
        return len(render_processes(sample["procs"]))
    return sample.get("renders", 0)


def stat_busy():
    f = open("/proc/stat").readline().split()[1:]
    v = list(map(int, f))
    idle = v[3] + v[4]
    return sum(v[:8]) - idle  # busy jiffies, all cpus


def pid_jiffies():
    out = {}
    for p in glob.glob("/proc/[0-9]*"):
        try:
            s = open(p + "/stat").read()
            rest = s[s.rindex(")") + 2:].split()
            out[int(p[6:])] = int(rest[11]) + int(rest[12])
        except Exception:
            pass
    return out


def proc_info(pid):
    p = f"/proc/{pid}"
    try:
        cmd = open(p + "/cmdline").read().replace("\0", " ").strip()
        comm = open(p + "/comm").read().strip()
        rss = int(open(p + "/statm").read().split()[1]) * os.sysconf("SC_PAGE_SIZE")
        start = int(open(p + "/stat").read().rsplit(")", 1)[1].split()[19]) / HZ
        up = float(open("/proc/uptime").read().split()[0])
        try:
            cwd = os.readlink(p + "/cwd")
        except Exception:
            cwd = ""
        ppid = int(open(p + "/stat").read().rsplit(")", 1)[1].split()[1])
        return dict(comm=comm, cmd=cmd[:300], rss_mb=round(rss / 2**20), elapsed_s=int(up - start), cwd=cwd, ppid=ppid)
    except Exception:
        return None


def project_of(info):
    text = info["cwd"] + " " + info["cmd"]
    for key, label in (("unit2-ravi-v1", "Unit 2 v1"), ("cut14", "Cut 14"), ("unit1", "Unit 1"),
                       ("cut13", "Cut 13"), ("ops/", "dashboard")):
        if key in text:
            return label
    return "other"


def mem():
    m = {}
    for line in open("/proc/meminfo"):
        k, v = line.split(":")
        m[k] = int(v.split()[0]) * 1024
    used = (m.get("AnonPages",0)+m.get("Shmem",0)) * 1024 // 1024  # our real usage (kB): process memory, not memory held outside the VM processes
    return used, m["MemTotal"]


def pressure(kind):
    try:
        line = open(f"/proc/pressure/{kind}").readline()
        return float(line.split()[1].split("=")[1])
    except Exception:
        return None


def main():
    live = 5.0
    if "--live-seconds" in sys.argv:
        live = float(sys.argv[sys.argv.index("--live-seconds") + 1])
    now = time.time()
    busy0, j0 = stat_busy(), pid_jiffies()
    time.sleep(live)
    busy1, j1 = stat_busy(), pid_jiffies()
    live_cores = (busy1 - busy0) / HZ / live

    # long-window CPU since last sample
    st = {}
    if os.path.exists(STATE):
        st = json.load(open(STATE))
    window_cores = None
    if st.get("busy") is not None and busy1 >= st["busy"] and now > st["t"]:
        window_cores = (busy1 - st["busy"]) / HZ / (now + live - st["t"])
    json.dump({"busy": busy1, "t": now + live}, open(STATE, "w"))

    procs = []
    for pid, j in j1.items():
        info = proc_info(pid)
        if not info or not any(w in info["comm"] for w in WATCH):
            continue
        if "collect.py" in info["cmd"] or "dashboard.py" in info["cmd"]:
            continue
        cpu = (j - j0.get(pid, j)) / HZ / live * 100
        info.update(pid=pid, cpu_pct=round(cpu, 1), project=project_of(info))
        procs.append(info)
    procs.sort(key=lambda x: -x["cpu_pct"])
    renders = render_processes(procs)   # Blender only; ffmpeg is CPU load, never a render
    ffmpeg_procs = [p for p in procs if p["comm"].startswith("ffmpeg")]

    used, total = mem()
    plan = json.load(open(os.path.join(OPS, "plan.json")))
    counts = {s: sum(1 for b in plan["blocks"] if b["status"] == s) for s in ("done", "running", "waiting", "blocked")}
    workers = []
    wp = os.path.join(OPS, "workers.json")
    if os.path.exists(wp):
        workers = json.load(open(wp)).get("workers", [])
    active = [w for w in workers if w.get("status") == "running"]

    sample = dict(
        t=int(now),
        cpu_live_pct=round(live_cores / BUDGET_CORES * 100, 1),
        cpu_window_pct=None if window_cores is None else round(window_cores / BUDGET_CORES * 100, 1),
        cpu_pressure=pressure("cpu"), mem_pressure=pressure("memory"),
        mem_used_gb=round(used / 2**30, 2), mem_pct=round(used / MEM_BUDGET * 100, 1),
        renders=len(renders), blender_renders=len(renders), ffmpeg_procs=len(ffmpeg_procs),
        render_projects=sorted({p["project"] for p in renders}),
        procs=procs[:8],
        workers=[{"name": w["name"], "task": w.get("task", ""), "blocks": w.get("blocks", []),
                  "quiet_s": w.get("last_activity_age_s")} for w in active],
        blocks=counts, blocks_total=len(plan["blocks"]),
    )
    with open(HIST, "a") as f:
        f.write(json.dumps(sample) + "\n")
    print(json.dumps({k: sample[k] for k in ("t", "cpu_live_pct", "cpu_window_pct", "cpu_pressure", "mem_pct", "renders", "render_projects", "blocks")}))


if __name__ == "__main__":
    main()
