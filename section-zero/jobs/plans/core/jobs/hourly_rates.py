#!/usr/bin/env python3
"""hourly_rates.py — shared hourly rate table (Hadi 2026-12-16 17:34, r-1236/D48).

One table both leads answer from, computed from git instance stamps only:
  production   run_kind production (adopted counted separately, never merged)
  graduation   run_kind test (star attempts)
  gap          side-quest/gap-filling work is NOT an instance, so it has no
               stamp to count: reported UNINSTRUMENTED, never estimated.
               Proxy shown beside it: lane TLDR wake files in the window
               (timestamped filenames), labelled proxy, not gap units.
Events counted in the window: ->CLAIMED (started), ->SUBMITTED (sealed),
->DONE, ->REJECTED, per bucket x side. Plus current CLAIMABLE/CLAIMED depth.
A rate without its window and denominator is decoration: both are printed.

usage: hourly_rates.py [--minutes 60] [--now ISO] [--out plan/HOURLY_RATES.md]
       hourly_rates.py --selftest
"""
import os, re, sys, glob, argparse, datetime as dt
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.abspath(os.path.join(HERE, "..", ".."))
HIST = re.compile(r"^- (\S+) (\S+?)->(\S+)", re.M)
FIELD = lambda txt, k: (re.search(rf"^{k}:\s*(\S+)", txt, re.M) or [None, ""])[1].strip("'\"#")
EVENTS = ("CLAIMED", "SUBMITTED", "DONE", "REJECTED")

def bucket(run_kind):
    return {"production": "production", "test": "graduation",
            "adopted": "adopted"}.get(run_kind, "unknown")

def parse_instance(txt):
    side = FIELD(txt, "side").split()[0] if FIELD(txt, "side") else "?"
    ev = []
    for ts, _a, b in HIST.findall(txt):
        try: ev.append((dt.datetime.fromisoformat(ts), b))
        except ValueError: continue
    return dict(type=FIELD(txt, "type_id"), side=side,
                bucket=bucket(FIELD(txt, "run_kind")),
                lifecycle=FIELD(txt, "lifecycle"), events=ev)

def collect(plans, start, end):
    counts, depth, types = Counter(), Counter(), Counter()
    for f in glob.glob(os.path.join(plans, "job_instances", "*.md")):
        r = parse_instance(open(f, errors="replace").read())
        if r["lifecycle"] in ("CLAIMABLE", "CLAIMED"):
            depth[(r["bucket"], r["side"], r["lifecycle"])] += 1
        for t, b in r["events"]:
            if start <= t <= end and b in EVENTS:
                counts[(r["bucket"], r["side"], b)] += 1
                if b == "DONE": types[(r["bucket"], r["type"])] += 1
    return counts, depth, types

def lane_wakes(plans, start, end):
    """Proxy only: timestamped lane TLDR files (ET filenames) in window."""
    out = Counter()
    for f in glob.glob(os.path.join(plans, "hq", "lane_tldr", "*", "*.md")):
        m = re.match(r"^(\d{8})-(\d{4})(-resp)?\.md$", os.path.basename(f))
        if not m: continue
        t = dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M")
        t = t.replace(tzinfo=dt.timezone(dt.timedelta(hours=-5))).astimezone(dt.timezone.utc)
        if start <= t <= end:
            out[(os.path.basename(os.path.dirname(f)), "resp" if m.group(3) else "wake")] += 1
    return out

def render(plans, minutes, now):
    end, start = now, now - dt.timedelta(minutes=minutes)
    counts, depth, types = collect(plans, start, end)
    wakes = lane_wakes(plans, start, end)
    L = [f"# HOURLY RATES — generated {now:%Y-%m-%dT%H:%M:%SZ} by core/jobs/hourly_rates.py; do not hand-edit",
         "", f"Window: last {minutes} min ({start:%H:%M}–{end:%H:%M} UTC). Source: job_instances history stamps.",
         "Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.",
         "", "| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |",
         "|---|---|---:|---:|---:|---:|---:|---:|"]
    for b in ("production", "graduation", "adopted", "unknown"):
        for side in ("noema", "ravi", "pool"):
            row = [counts[(b, side, e)] for e in EVENTS]
            d = [depth[(b, side, s)] for s in ("CLAIMABLE", "CLAIMED")]
            if any(row) or any(d):
                L.append(f"| {b} | {side} | " + " | ".join(map(str, row + d)) + " |")
    for b in ("production", "graduation"):
        tot = {e: sum(counts[(b, s, e)] for s in ("noema", "ravi", "pool")) for e in EVENTS}
        L.append(f"| **{b} total** | both | {tot['CLAIMED']} | {tot['SUBMITTED']} | {tot['DONE']} | {tot['REJECTED']} | "
                 f"{sum(depth[(b,s,'CLAIMABLE')] for s in ('noema','ravi','pool'))} | "
                 f"{sum(depth[(b,s,'CLAIMED')] for s in ('noema','ravi','pool'))} |")
    done_types = sorted(((n, b, t) for (b, t), n in types.items()), reverse=True)
    L += ["", "DONE by type in window: " + (", ".join(f"{t} ({b}) {n}" for n, b, t in done_types) or "none"),
          "", "GAP / SIDE-QUEST: UNINSTRUMENTED — gap units land as notes/checker commits, not instances,",
          "so no stamp exists to count; any number here would be invented. Fix: gap streams stamp a",
          "one-line record (stream, unit, landed sha, minutes) the same commit as the unit.",
          "Proxy (lane TLDR files in window, NOT gap units): " +
          (", ".join(f"{k[0]} {k[1]} {v}" for k, v in sorted(wakes.items())) or "none"),
          "", "Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).",
          "Production claimable 0 with coverage complete/held is not starvation; graduation claimable",
          "all on one side is allocation, named in PIPELINE.md RED lines."]
    return "\n".join(L) + "\n"

def selftest():
    import tempfile, shutil
    d = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(d, "job_instances")); os.makedirs(os.path.join(d, "hq", "lane_tldr", "Execute"))
        now = dt.datetime(2026, 12, 16, 22, 45, tzinfo=dt.timezone.utc)
        def inst(name, kind, side, life, hist):
            open(os.path.join(d, "job_instances", name), "w").write(
                f"---\ntype_id: T-{name}\nrun_kind: {kind}\nside: {side}\nlifecycle: {life}\nhistory:\n{hist}---\n")
        inst("a.md", "production", "ravi", "DONE",
             "- 2026-12-16T22:10:00+00:00 CLAIMABLE->CLAIMED x\n- 2026-12-16T22:30:00+00:00 SUBMITTED->DONE x\n")
        inst("b.md", "test", "noema", "CLAIMABLE",
             "- 2026-12-16T20:00:00+00:00 SUBMITTED->DONE old, outside window\n")
        inst("c.md", "adopted", "ravi", "DONE",
             "- 2026-12-16T22:40:00+00:00 SUBMITTED->DONE x\n")
        inst("d.md", "banana", "noema", "CLAIMED",
             "- 2026-12-16T22:41:00+00:00 CLAIMABLE->CLAIMED x\n")
        open(os.path.join(d, "hq", "lane_tldr", "Execute", "20261216-1730.md"), "w").write("x")
        s = render(d, 60, now)
        assert "| production | ravi | 1 | 0 | 1 | 0 | 0 | 0 |" in s, s
        assert "| graduation | noema | 0 | 0 | 0 | 0 | 1 | 0 |" in s, s  # old DONE excluded
        assert "| adopted | ravi | 0 | 0 | 1 | 0 | 0 | 0 |" in s, s     # never merged into production
        assert "| unknown | noema | 1 | 0 | 0 | 0 | 0 | 1 |" in s, s    # banana kind named, not dropped
        assert "UNINSTRUMENTED" in s and "Execute wake 1" in s, s
        print("hourly_rates selftest 5/5 PASS")
    finally:
        shutil.rmtree(d)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--minutes", type=int, default=60)
    ap.add_argument("--now"); ap.add_argument("--out"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest: selftest(); sys.exit(0)
    now = dt.datetime.fromisoformat(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
    text = render(PLANS, a.minutes, now)
    if a.out:
        dest = a.out if os.path.isabs(a.out) else os.path.join(PLANS, a.out)
        open(dest, "w").write(text); print("wrote", dest)
    else: print(text)
