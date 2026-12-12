#!/usr/bin/env python3
"""Rolling job statistics for the 5-min TLDR (Hadi 2026-12-11 20:58: moving windows, not totals).

Reads job front matter (plans/jobs/ctx/*.md) and COMPLETENESS.json, appends a completeness
snapshot to context/completeness_history.jsonl, prints JSON (--json) or a short text board.
Finish time = front-matter `updated` of jobs whose status is done / done-unreviewed.
Windows: last 5 min, last 1 h, last 3 h, today (since 00:00 EST); hourly buckets for the last 6 h.
No GitHub calls.
"""
import json, os, re, sys, glob, datetime as dt
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/New_York")
HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.dirname(HERE)
JOBS = os.path.join(PLANS, "jobs", "ctx")
HIST = os.path.join(HERE, "completeness_history.jsonl")
DONE = {"done", "done-unreviewed"}


def fm(path):
    try:
        txt = open(path, encoding="utf-8", errors="replace").read(6000)
    except OSError:
        return None
    if not txt.startswith("---"):
        return None
    end = txt.find("\n---", 3)
    if end < 0:
        return None
    d, sub = {}, None
    for line in txt[3:end].splitlines():
        if not line.strip():
            continue
        if line.startswith("  ") and sub is not None:
            m = re.match(r"\s+([\w-]+):\s*(.*)", line)
            if m:
                d[sub][m.group(1)] = m.group(2).strip().strip('"')
            continue
        m = re.match(r"([\w-]+):\s*(.*)", line)
        if not m:
            continue
        k, v = m.group(1), m.group(2).strip()
        if v == "":
            d[k] = {}
            sub = k
        else:
            sub = None
            d[k] = v.strip('"')
    return d


def ptime(s):
    if not s:
        return None
    s = str(s).strip().strip('"')[:16]
    for f in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            return dt.datetime.strptime(s, f).replace(tzinfo=TZ)
        except ValueError:
            pass
    return None


def main():
    now = dt.datetime.now(TZ)
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    wins = {"5m": now - dt.timedelta(minutes=5), "1h": now - dt.timedelta(hours=1),
            "3h": now - dt.timedelta(hours=3), "today": midnight}
    rows = []
    for p in glob.glob(os.path.join(JOBS, "*.md")):
        d = fm(p)
        if not d or d.get("status") not in DONE:
            continue
        t = ptime(d.get("updated"))
        if not t or t > now + dt.timedelta(minutes=20):
            continue
        rv = d.get("review") if isinstance(d.get("review"), dict) else {}
        # finish time = review end (HH:MM[:SS]) on the updated date when present; later edits
        # (e.g. redo bookkeeping that touches `updated`) must not re-count an old job as new.
        re_end = re.match(r"(\d{1,2}):(\d{2})", str(rv.get("end") or ""))
        if re_end:
            te = t.replace(hour=int(re_end.group(1)), minute=int(re_end.group(2)))
            if te > t + dt.timedelta(minutes=5):
                te -= dt.timedelta(days=1)
            t = te
        eff = (rv.get("effective") or "").lower()
        mins = None
        try:
            mins = float(rv.get("minutes"))
        except (TypeError, ValueError):
            pass
        fam = (d.get("family") or "?").upper()
        rows.append({"t": t, "fam": fam, "tier": d.get("tier") or "-", "owner": d.get("owner") or "-",
                     "stage": d.get("stage") or "-", "eff": eff, "min": mins,
                     "build": fam in {"PLAN", "EXEC", "EXECUTE", "VERIFY", "SKEL", "ATOM", "PLAN-ATOM", "RECIPE"}
                     or (d.get("stage") in {"plan", "execute", "verify"})})

    def stats(since, until=now):
        r = [x for x in rows if since <= x["t"] <= until]
        # REVIEW-N verdicts judge Noema's OLD rows, not the reviewer job's own work: report apart
        rev = [x for x in r if x["eff"] in ("yes", "no", "partial") and x["fam"] != "REVIEW-N"]
        eff = [x for x in rev if x["eff"] == "yes"]
        hrs = max((until - since).total_seconds() / 3600, 1 / 60)
        ms = sorted(x["min"] for x in r if x["min"] is not None)
        fams, tiers, own = {}, {}, {}
        for x in r:
            fams[x["fam"]] = fams.get(x["fam"], 0) + 1
            tiers[x["tier"]] = tiers.get(x["tier"], 0) + 1
            own[x["owner"]] = own.get(x["owner"], 0) + 1
        revn = [x for x in r if x["fam"] == "REVIEW-N"]
        eff_rate = (len(eff) / len(rev)) if rev else None
        return {"review_n_done": len(revn), "review_n_old_rows_effective": sum(x["eff"] == "yes" for x in revn),
                "effective_speed_per_hour": round(len([x for x in r if x["fam"] != "REVIEW-N"]) / hrs * eff_rate, 1) if eff_rate is not None else None,
                "finished": len(r), "per_hour": round(len(r) / hrs, 1), "reviewed": len(rev),
                # FIX-2136 (Hadi 21:33): how much of what finished has a reviewer verdict at all
                "review_coverage_pct": round(100 * len(rev) / max(1, len([x for x in r if x["fam"] != "REVIEW-N"]))) if r else None,
                "effective": len(eff), "effective_pct": round(100 * len(eff) / len(rev)) if rev else None,
                "build_share_pct": round(100 * sum(x["build"] for x in r) / len(r)) if r else None,
                "median_min": ms[len(ms) // 2] if ms else None,
                "families": dict(sorted(fams.items(), key=lambda kv: -kv[1])[:8]),
                "tiers": tiers, "owners": own}

    out = {"generated": now.strftime("%Y-%m-%d %H:%M %Z"), "windows": {k: stats(v) for k, v in wins.items()}}
    hours = []
    for i in range(6, 0, -1):
        a = (now - dt.timedelta(hours=i)).replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=1)
        a = now - dt.timedelta(hours=i)
        b = a + dt.timedelta(hours=1)
        s = stats(a, b)
        hours.append({"hour_ending": b.strftime("%H:%M"), "finished": s["finished"], "effective_pct": s["effective_pct"]})
    out["hourly_last6"] = hours

    # completeness snapshot + deltas
    comp = {}
    try:
        c = json.load(open(os.path.join(HERE, "COMPLETENESS.json")))
        comp = {"t": now.strftime("%Y-%m-%d %H:%M"), "overall": c.get("overall"), "req": c.get("req_overall"),
                "plan_ready": c.get("plan_ready"), "all_rows_met": c.get("all_rows_met")}
        hist = []
        if os.path.exists(HIST):
            for line in open(HIST):
                try:
                    hist.append(json.loads(line))
                except ValueError:
                    pass
        if not hist or hist[-1].get("t") != comp["t"]:
            with open(HIST, "a") as f:
                f.write(json.dumps(comp) + "\n")
            hist.append(comp)

        def at(delta):
            target = now - delta
            best = None
            for h in hist:
                ht = ptime(h.get("t"))
                if ht and ht <= target:
                    best = h
            return best
        ref = {"1h": at(dt.timedelta(hours=1)), "3h": at(dt.timedelta(hours=3))}
        first_today = next((h for h in hist if (ptime(h.get("t")) or now) >= midnight), None)
        ref["today"] = first_today
        deltas = {}
        for k, h in ref.items():
            if h and h is not comp:
                deltas[k] = {"overall_pts": round((comp["overall"] or 0) - (h.get("overall") or 0), 1),
                             "plan_ready": (comp["plan_ready"] or 0) - (h.get("plan_ready") or 0),
                             "since": h.get("t"),
                             "req_pts": {r: round((comp["req"] or {}).get(r, 0) - (h.get("req") or {}).get(r, 0), 1)
                                         for r in (comp["req"] or {})}}
            else:
                deltas[k] = None
        comp["deltas"] = deltas
        comp["history_points"] = len(hist)
    except Exception as e:  # report, never invent
        comp = {"error": str(e)}
    out["completeness"] = comp

    if "--json" in sys.argv:
        print(json.dumps(out, indent=1, default=str))
        return
    w = out["windows"]
    for k in ("5m", "1h", "3h", "today"):
        s = w[k]
        print(f"{k:>5}: {s['finished']:4d} finished  {s['per_hour']:6.1f}/h  eff {s['effective_pct']}%  build {s['build_share_pct']}%  median {s['median_min']}")
    print("hourly:", " ".join(f"{h['hour_ending']}={h['finished']}" for h in hours))
    print("completeness:", json.dumps({k: comp.get(k) for k in ("overall", "plan_ready", "deltas")}, default=str)[:800])


if __name__ == "__main__":
    main()
