#!/usr/bin/env python3
"""lane_speed.py — is testing actually faster? (Hadi 2026-12-16 03:57: "test this to
make sure that you are effectively increasing the speed of testing").

Reads only files in the plans tree (no GitHub):
  * lane TLDR files plans/hq/lane_tldr/<Lane>/<YYYYMMDD-HHMM>.md  (not -resp)
      -> per lane per hour: wakes, picks, picked-none share, worker own-minutes
  * job instance history lines (plans/job_instances/*.md)
      -> waits: CLAIMABLE->CLAIMED (job waiting for a lane) and
         SUBMITTED->DONE|REJECTED (run waiting for its cross-review)
Compares the era before the 3-minute lanes (claimed before CUTOFF) with after.

usage: lane_speed.py [--cutoff 2026-12-16T03:49] [--since 2026-12-15T22:00] [--selftest]
"""
import os, re, sys, glob, argparse, statistics, datetime as dt
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.abspath(os.path.join(HERE, "..", ".."))
LANES = ("Context", "TestB", "Production", "Execute")

def parse_tldr(text):
    """-> dict(picked: bool, own: float|None)"""
    m = re.search(r"^picked:\s*(.+)$", text, re.M)
    if not m: return None
    picked = not m.group(1).strip().lower().startswith("none")
    own = None
    o = re.search(r"own\s+([0-9.]+)\s*min", text)
    if o and picked:
        try: own = float(o.group(1))
        except ValueError: own = None
    return dict(picked=picked, own=own)

def tldr_rows(plans=PLANS):
    rows = []
    for lane in LANES:
        seen = set()
        # WAKEUP rename: legacy lane_tldr + new lane_wakeup (Hadi 22:19-22:22);
        # a migrated wake present in both dirs is one wake, not two.
        for f in glob.glob(os.path.join(plans, "hq", "lane_wakeup", lane, "*.md")) + glob.glob(os.path.join(plans, "hq", "lane_tldr", lane, "*.md")):
            b = os.path.basename(f)
            m = re.match(r"^(\d{8})-(\d{4})\.md$", b)
            if not m or b in seen: continue
            seen.add(b)
            try: t = dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M").replace(tzinfo=ET)
            except ValueError: continue  # impossible date/time in the name: skip, never crash the report
            if not os.path.isfile(f) or os.path.islink(f): continue
            r = parse_tldr(open(f, errors="replace").read())
            if r: rows.append(dict(lane=lane, t=t, **r))
    return rows

HIST = re.compile(r"^- (\S+) (\S+?)->(\S+)", re.M)

def instance_waits(plans=PLANS):
    out = []
    for f in glob.glob(os.path.join(plans, "job_instances", "*.md")):
        iid = os.path.basename(f)[:-3]
        txt = open(f, errors="replace").read()
        ev = {}
        for ts, a, b in HIST.findall(txt):
            try: t = dt.datetime.fromisoformat(ts)
            except ValueError: continue
            if t.tzinfo is None: continue  # naive stamp: never guess its timezone
            t = t.astimezone(ET)
            ev.setdefault(b, t)                       # first time it entered each state
        prod = "PROD" in iid or re.search(r"^run_kind:\s*production", txt, re.M)
        rec = dict(iid=iid, prod=bool(prod))
        if "CLAIMABLE" in ev and "CLAIMED" in ev and ev["CLAIMED"] >= ev["CLAIMABLE"]:
            rec["claim_wait"] = (ev["CLAIMED"] - ev["CLAIMABLE"]).total_seconds() / 60; rec["claimed"] = ev["CLAIMED"]
        end = ev.get("DONE") or ev.get("REJECTED")
        if "SUBMITTED" in ev and end and end >= ev["SUBMITTED"]:
            rec["review_wait"] = (end - ev["SUBMITTED"]).total_seconds() / 60; rec["submitted"] = ev["SUBMITTED"]
        out.append(rec)
    return out

def med(xs): return f"{statistics.median(xs):.1f}" if xs else "-"

def report(rows, waits, cutoff, since):
    L = []
    L.append(f"lane_speed  generated {dt.datetime.now(ET):%Y-%m-%d %H:%M %Z}  cutoff {cutoff:%H:%M} (3-min lanes from here)  since {since:%m-%d %H:%M}")
    L.append("")
    L.append("PER LANE PER HOUR (lane TLDR files)")
    L.append(f"{'hour':<11}{'lane':<11}{'wakes':>6}{'picks':>6}{'none%':>7}{'own-min':>9}")
    buckets = {}
    for r in rows:
        if r["t"] < since: continue
        k = (r["t"].strftime("%m-%d %H:00"), r["lane"]); buckets.setdefault(k, []).append(r)
    for (h, lane) in sorted(buckets):
        rs = buckets[(h, lane)]; p = [r for r in rs if r["picked"]]
        own = sum(r["own"] or 0 for r in p)
        L.append(f"{h:<11}{lane:<11}{len(rs):>6}{len(p):>6}{100*(len(rs)-len(p))/len(rs):>6.0f}%{own:>9.1f}")
    L.append("")
    L.append("ERA COMPARISON")
    for name, sel in (("before", lambda t: since <= t < cutoff), ("after", lambda t: t >= cutoff)):
        rs = [r for r in rows if sel(r["t"])]
        p = [r for r in rs if r["picked"]]
        hrs = {}
        for r in rs: hrs.setdefault(r["t"].strftime("%m-%d %H"), 0)
        span_h = max(len(hrs), 1)
        cw = [w["claim_wait"] for w in waits if "claim_wait" in w and not w["prod"] and sel(w["claimed"])]
        rw = [w["review_wait"] for w in waits if "review_wait" in w and not w["prod"] and sel(w["submitted"])]
        L.append(f"  {name:<7} wakes {len(rs):>3} · picks {len(p):>3} · picked-none {100*(len(rs)-len(p))/max(len(rs),1):.0f}% · "
                 f"picks/hour {len(p)/span_h:.1f} · own-min {sum(r['own'] or 0 for r in p):.1f}")
        L.append(f"          test job waits for a lane (CLAIMABLE->CLAIMED) median {med(cw)} min (n={len(cw)}) · "
                 f"run waits for cross-review (SUBMITTED->DONE/REJECTED) median {med(rw)} min (n={len(rw)})")
    L.append("")
    L.append("Read: faster testing = lower claim wait and review wait per job, not more wakes. "
             "A high picked-none share means lanes are starved: the fix is minting, not cadence.")
    return "\n".join(L)

def selftest():
    import tempfile, shutil
    d = tempfile.mkdtemp(); ok = 0
    try:
        os.makedirs(os.path.join(d, "hq", "lane_tldr", "Context")); os.makedirs(os.path.join(d, "job_instances"))
        open(os.path.join(d, "hq/lane_tldr/Context/20261216-0300.md"), "w").write("picked: A (T@v1)\nstamps: own 2.0 min · wall 4 min\n")
        open(os.path.join(d, "hq/lane_tldr/Context/20261216-0353.md"), "w").write("picked: none — exit 4\nstamps: claimed none · submitted none · own 0 min\n")
        open(os.path.join(d, "hq/lane_tldr/Context/20261216-0353-resp.md"), "w").write("picked: none\n")
        rows = tldr_rows(d); assert len(rows) == 2, rows; ok += 1                       # -resp excluded
        assert sum(r["own"] or 0 for r in rows) == 2.0; ok += 1                           # none -> no own minutes
        open(os.path.join(d, "job_instances/A-ravi-R1.md"), "w").write(
            "---\nlifecycle: DONE\n---\n- 2026-12-16T08:00:00+00:00 PENDING->CLAIMABLE x\n- 2026-12-16T08:06:00+00:00 CLAIMABLE->CLAIMED by c\n"
            "- 2026-12-16T08:08:00+00:00 RUNNING->SUBMITTED o\n- 2026-12-16T08:20:00+00:00 IN_REVIEW->DONE\n")
        open(os.path.join(d, "job_instances/B-ravi-PROD.md"), "w").write("---\nrun_kind: production\n---\n")
        w = {x["iid"]: x for x in instance_waits(d)}
        assert abs(w["A-ravi-R1"]["claim_wait"] - 6) < 1e-6 and abs(w["A-ravi-R1"]["review_wait"] - 12) < 1e-6; ok += 1
        assert w["B-ravi-PROD"]["prod"]; ok += 1
        cut = dt.datetime(2026, 12, 16, 3, 49, tzinfo=ET); since = dt.datetime(2026, 12, 15, 22, tzinfo=ET)
        os.makedirs(os.path.join(d, "hq", "lane_wakeup", "Context"))
        open(os.path.join(d, "hq/lane_wakeup/Context/20261216-0300.md"), "w").write("picked: A (T@v1)\nstamps: own 2.0 min\n")
        open(os.path.join(d, "hq/lane_tldr/Context/20261340-9999.md"), "w").write("picked: A\n")
        assert len(tldr_rows(d)) == 2; ok += 1  # migrated copy deduped; impossible date skipped, no crash
        open(os.path.join(d, "job_instances/C-noema-R1.md"), "w").write(
            "- 2026-12-16T08:00:00 PENDING->CLAIMABLE\n- 2026-12-16T08:06:00 CLAIMABLE->CLAIMED\n")
        w2 = {x["iid"]: x for x in instance_waits(d)}
        assert "claim_wait" not in w2["C-noema-R1"]; ok += 1  # naive stamps never timezone-guessed
        rep = report(rows, list(w.values()), cut, since)
        assert "before  wakes   1" in rep and "after   wakes   1" in rep and "picked-none 100%" in rep; ok += 1
    finally: shutil.rmtree(d)
    print(f"lane_speed selftest PASS {ok}/{ok}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cutoff", default="2026-12-16T03:49")
    ap.add_argument("--since", default="2026-12-15T22:00")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest: return selftest()
    cut = dt.datetime.fromisoformat(a.cutoff).replace(tzinfo=ET)
    since = dt.datetime.fromisoformat(a.since).replace(tzinfo=ET)
    print(report(tldr_rows(), instance_waits(), cut, since))

if __name__ == "__main__":
    main()
