#!/usr/bin/env python3
"""report_watch.py -- read-only watcher over report HISTORY.jsonl (generic).

Hadi 2026-12-14 19:27: "policies when you see a chat reporting minimal work…
use those as a signal… so you can see if they are repeating the same thing."
Run by Ravi-main every TLDR/manifesto wake; act the same turn on every flag.

Flags (one line each):
  MINIMAL-STREAK  job with >=3 consecutive MINIMAL runs while its queue lane has claimable rows
  REPEAT          job whose last two history lines carry the same body_sha256
  SILENT          job with no history line within 2x its interval (or never logged)
  FULL-ZERO       FULL run with output_count 0 (expensive busywork), in the last --window-h hours

Usage: report_watch.py [--history P] [--config P] [--now ISO] [--no-queue] | --test
Exit 0 always (read-only reporter); prints "report_watch: 0 flags" when clean.
"""
import argparse, datetime, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DEF_HIST = os.path.expanduser(
    "~/workspace/goals/section-zero-polish-through-language-space/hidden_files/reports/HISTORY.jsonl")
DEF_CFG = os.path.join(HERE, "report_watch.config.json")


def parse_at(s):
    d = datetime.datetime.fromisoformat(s)
    if d.tzinfo is None:
        d = d.astimezone()
    return d


def load_history(path):
    out = []
    if not os.path.exists(path):
        return out
    for i, line in enumerate(open(path)):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
            r["_at"] = parse_at(r["at"])
            out.append(r)
        except Exception:
            continue  # malformed line: skip, never crash the watcher
    out.sort(key=lambda r: r["_at"])
    return out


def queue_claimable(lane_queue, lane, cache):
    if lane in cache:
        return cache[lane]
    n = None
    try:
        p = subprocess.run(["python3", os.path.expanduser(lane_queue), lane],
                           capture_output=True, text=True, timeout=90)
        m = re.search(r"#\s*lane\s+\S+:\s*(\d+)\s+claimable", p.stdout)
        n = int(m.group(1)) if m else 0
        m2 = re.search(r"claimable by %s:\s*(\d+)" % re.escape(lane), p.stdout)
        if m2:
            n = max(n, int(m2.group(1)))
    except Exception:
        n = None
    cache[lane] = n
    return n


def watch(hist, cfg, now, claimable_fn, window_h=24):
    flags = []
    jobs = cfg.get("jobs", {})
    by_job = {}
    for r in hist:
        by_job.setdefault(r["job"], []).append(r)
    names = sorted(set(jobs) | set(by_job))
    hist_start = hist[0]["_at"] if hist else now  # report history began 2026-12-14 19:37 EST
    for job in names:
        runs = by_job.get(job, [])
        jc = jobs.get(job, {})
        if jc.get("paused"):
            continue  # Hadi paused the lane (FOCUS F0 2026-12-14 23:44); silence is ordered, not a fault
        iv = jc.get("interval_min")
        # (c) silent
        if iv:
            if not runs:
                # Grace: a job whose interval exceeds the age of report
                # history may simply not have run since logging began
                # (sz-storage-audit-4h: last run 18:11, rule 19:27, next
                # 21:56 -- SILENT-never was a false alarm, row 62122).
                # Flag never-logged only once 2x interval of history exists
                # (or since the job's optional watch_since, if earlier).
                since = hist_start
                if jc.get("watch_since"):
                    try:
                        since = min(since, parse_at(jc["watch_since"]))
                    except Exception:
                        pass
                if (now - since).total_seconds() / 60 > 2 * iv:
                    flags.append(f"SILENT {job}: no history line ever (interval {iv} min)")
            else:
                age = (now - runs[-1]["_at"]).total_seconds() / 60
                if age > 2 * iv:
                    flags.append(f"SILENT {job}: last report {age:.0f} min ago > 2x{iv} min")
        if not runs:
            continue
        # (a) minimal streak with claimable work
        streak = 0
        for r in reversed(runs):
            if str(r.get("tier", "")).upper() == "MINIMAL":
                streak += 1
            else:
                break
        if streak >= 3:
            lane = jc.get("queue_lane")
            n = claimable_fn(lane) if lane else None
            if n:
                flags.append(f"MINIMAL-STREAK {job}: {streak} MINIMAL in a row while lane {lane} has {n} claimable"
                             f" (last blocker: {runs[-1].get('blocker','-')})")
        # (b) repeating
        if len(runs) >= 2 and runs[-1].get("body_sha256") and runs[-1].get("body_sha256") == runs[-2].get("body_sha256"):
            flags.append(f"REPEAT {job}: identical report twice in a row ({runs[-1]['body_sha256'][:10]}, tier {runs[-1].get('tier')})")
        # (d) FULL with zero output
        for r in runs:
            if (str(r.get("tier", "")).upper() == "FULL" and int(r.get("output_count") or 0) == 0
                    and (now - r["_at"]).total_seconds() <= window_h * 3600):
                flags.append(f"FULL-ZERO {job}: FULL run at {r['at']} with output_count 0 (expensive busywork)")
    return flags


def run_test():
    now = parse_at("2026-12-14T20:00:00-05:00")
    def rec(job, mins_ago, tier, out=1, sha=None):
        at = (now - datetime.timedelta(minutes=mins_ago)).isoformat()
        return {"at": at, "job": job, "lane": "L", "tier": tier, "output_count": out,
                "rows": [], "body_sha256": sha or f"{job}-{mins_ago}", "blocker": "-"}
    lines = [
        # streak with claimable -> flag
        rec("j-streak", 90, "MINIMAL"), rec("j-streak", 60, "MINIMAL"), rec("j-streak", 30, "MINIMAL"), rec("j-streak", 1, "MINIMAL"),
        # streak but empty queue -> no flag
        rec("j-idle", 60, "MINIMAL"), rec("j-idle", 30, "MINIMAL"), rec("j-idle", 1, "MINIMAL"),
        # streak broken by STANDARD -> no flag
        rec("j-broken", 60, "MINIMAL"), rec("j-broken", 30, "MINIMAL"), rec("j-broken", 1, "STANDARD"),
        # repeat
        rec("j-repeat", 30, "STANDARD", sha="same"), rec("j-repeat", 1, "STANDARD", sha="same"),
        # not repeat (A B A)
        rec("j-aba", 60, "STANDARD", sha="A"), rec("j-aba", 30, "STANDARD", sha="B"), rec("j-aba", 1, "STANDARD", sha="A"),
        # silent: interval 15, last 40 min ago
        rec("j-silent", 40, "STANDARD"), rec("j-paused", 400, "STANDARD"),
        # ok fresh: interval 15, last 20 min ago (<30)
        rec("j-fresh", 20, "STANDARD"),
        # FULL zero
        rec("j-full0", 5, "FULL", out=0), rec("j-fullok", 5, "FULL", out=4),
    ]
    tmp = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
    for l in lines:
        tmp.write(json.dumps(l) + "\n")
    tmp.write("not json\n")
    tmp.close()
    cfg = {"jobs": {
        "j-streak": {"interval_min": 30, "queue_lane": "busy"},
        "j-idle": {"interval_min": 30, "queue_lane": "empty"},
        "j-broken": {"interval_min": 30, "queue_lane": "busy"},
        "j-repeat": {"interval_min": 30}, "j-aba": {"interval_min": 30},
        "j-silent": {"interval_min": 15}, "j-fresh": {"interval_min": 15},
        "j-full0": {"interval_min": 30}, "j-fullok": {"interval_min": 30},
        "j-never": {"interval_min": 30},
        # never logged but interval 240 > history age 90m -> grace, no flag
        "j-never-young": {"interval_min": 240},
    }}
    flags = watch(load_history(tmp.name), cfg, now, lambda lane: {"busy": 7, "empty": 0}.get(lane, 0))
    os.unlink(tmp.name)
    expect = {("MINIMAL-STREAK", "j-streak"), ("REPEAT", "j-repeat"), ("SILENT", "j-silent"),
              ("SILENT", "j-never"), ("FULL-ZERO", "j-full0")}
    got = {(f.split()[0], f.split()[1].rstrip(":")) for f in flags}
    ok = True
    for e in sorted(expect):
        res = "PASS" if e in got else "FAIL"
        ok &= e in got
        print(f"{res} planted {e[0]} {e[1]} flagged")
    for g in sorted(got - expect):
        ok = False
        print(f"FAIL unexpected flag {g[0]} {g[1]}")
    for clean in ("j-idle", "j-broken", "j-aba", "j-fresh", "j-fullok", "j-never-young"):
        hit = any(g[1] == clean for g in got)
        ok &= not hit
        print(f"{'FAIL' if hit else 'PASS'} clean case {clean} not flagged")
    print("report_watch --test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--history", default=os.environ.get("REPORT_HISTORY", DEF_HIST))
    ap.add_argument("--config", default=DEF_CFG)
    ap.add_argument("--now")
    ap.add_argument("--window-h", type=float, default=24)
    ap.add_argument("--no-queue", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args(argv)
    if a.test:
        return run_test()
    cfg = json.load(open(a.config))
    now = parse_at(a.now) if a.now else datetime.datetime.now().astimezone()
    cache = {}
    fn = (lambda lane: None) if a.no_queue else (lambda lane: queue_claimable(cfg.get("lane_queue", ""), lane, cache))
    flags = watch(load_history(a.history), cfg, now, fn, a.window_h)
    for f in flags:
        print(f)
    print(f"report_watch: {len(flags)} flags")
    return 0


if __name__ == "__main__":
    sys.exit(main())
