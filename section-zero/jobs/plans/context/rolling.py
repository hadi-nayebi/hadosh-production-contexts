#!/usr/bin/env python3
"""Rolling job statistics for the 5-min TLDR (Hadi 2026-12-11 20:58: moving windows, not totals).

Reads job front matter (plans/jobs/ctx/*.md) and COMPLETENESS.json, reads (never appends)
context/completeness_history.jsonl, prints JSON (--json) or a short text board.
CTX-SCORER-ONE-WRITER-0344 (row 35670): completeness.py is the ONE history writer.
Rolling used to append its own unlabelled points scored over a different universe
(old-alias tombstones included: overall 49.3 vs completeness 55.0 at 03:28/03:29),
so the history alternated universes and oscillated +-5pt. Rolling now scores the
same universe as completeness.py, labels both universes in its output, computes
deltas only against labelled all_files points, and writes no history point.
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


SECT_COUNTED = {"CLOCK", "EVENTS", "STABLE", "PROPOSED", "PICTURE", "HADI", "CONCEPTS", "AUDIO", "ASSETS", "HANDOFF"}
BSNAP = os.path.join(HERE, "completeness_beats.jsonl")
SKEL_BATCHES = ["b040-045", "b046-050", "b051-055", "b056-060", "b061-065", "b066-071", "b072-075a", "b076-080",
                "b081-082d", "b083-086a", "b086b-087", "b088-092b", "b093-094d", "b094e-094j", "b095-099", "b102-109"]


def bkey(b):
    m = re.match(r"[Bb](\d+)([a-z]*)", b or "")
    return (int(m.group(1)), m.group(2)) if m else (0, "")


def batch_of(beat):
    k = bkey(beat)
    for name in SKEL_BATCHES:
        a, b = name[1:].split("-")
        if bkey("B" + a) <= k <= bkey("B" + b):
            return name
    return beat


def collapse_skel(rows):
    out, groups = [], {}
    for x in rows:
        if x["fam"] == "SKEL":
            groups.setdefault(batch_of(x["beat"]), []).append(x)
        else:
            out.append(x)
    for name, xs in groups.items():
        y = dict(max(xs, key=lambda z: z["t"]))
        y["id"], y["beat"], y["batch_jobs"] = "SKEL-" + name, "", len(xs)
        out.append(y)
    return out


def count_status(st):
    n = 0
    for p in glob.glob(os.path.join(JOBS, "*.md")):
        d = fm(p)
        if d and d.get("status") == st:
            n += 1
    return n


def live_completeness():
    import completeness as C
    # Same universe as completeness.py main(): old-alias tombstones excluded.
    files = [f for f in glob.glob(os.path.join(HERE, "B*.md")) if re.match(r"B\d", os.path.basename(f))
             and "-ALT-" not in f and not C.beatids.is_old_alias(os.path.basename(f)[:-3])]
    ds = [C.detail(f) for f in files]
    req = {}
    for k in C.REQS:
        ap = [d for d in ds if d["met"][k] is not None]
        req[k] = round(100.0 * sum(1 for d in ap if d["met"][k]) / len(ap), 1) if ap else None
    now = dt.datetime.now(TZ).strftime("%Y-%m-%d %H:%M")
    per = {d["beat"]: sum(1 for v in d["met"].values() if v) for d in ds}
    last = None
    if os.path.exists(BSNAP):
        with open(BSNAP) as f:
            for line in f:
                last = line
    if not last or json.loads(last).get("t") != now:
        with open(BSNAP, "a") as f:
            f.write(json.dumps({"t": now, "met": per}) + "\n")
    ready = [d["beat"] for d in ds if d["plan_ready"]]
    canon = C.canonical_beat_ids(); canon_set = set(canon)
    return {"overall": round(sum(d["score"] for d in ds) / len(ds), 1), "req_overall": req,
            "plan_ready": len(ready), "all_rows_met": sum(1 for d in ds if not any(v is False for v in d["met"].values())),
            "plan_ready_universe": "all_files", "plan_ready_all_files": len(ready),
            "beats_all_files": len(ds),
            "plan_ready_canonical": sum(1 for b in ready if b in canon_set),
            "beats_canonical": len(canon),
            "plan_ready_noncanonical": len([b for b in ready if b not in canon_set])}


def beat_snapshots(now):
    out = []
    if os.path.exists(BSNAP):
        for line in open(BSNAP):
            try:
                j = json.loads(line)
                out.append((ptime(j["t"]), j["met"]))
            except (ValueError, KeyError):
                pass
    return [o for o in out if o[0]]


def outcome(x, snaps):
    """landed = a line tagged with this job id sits in a section completeness.py reads;
    moved = the beat's met-row count rose between the last snapshot before start and the first after finish
    (None when no bracketing snapshots exist — snapshots started 2026-12-11 21:58)."""
    landed, moved = False, None
    beat = x.get("beat")
    p = os.path.join(HERE, beat + ".md") if beat else None
    if p and os.path.exists(p) and x.get("id"):
        cur = None
        for ln in open(p, encoding="utf-8", errors="replace"):
            if ln.startswith("## "):
                cur = re.sub(r"[^A-Z]", "", (ln[3:].split() or [""])[0].upper())
            elif (cur in SECT_COUNTED or (cur == "TX" and x.get("fam") == "TX")) and x["id"] in ln and ln.strip().startswith(("-", "|")):
                landed = True
                break
    if beat and snaps:
        st = x.get("start") or (x["t"] - dt.timedelta(minutes=5))
        before = [m for t, m in snaps if t <= st]
        after = [m for t, m in snaps if t >= x["t"]]
        if before and after and beat in before[-1] and beat in after[0]:
            moved = after[0][beat] > before[-1][beat]
    return {"landed": landed, "moved": moved}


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
        st = None
        ms_ = re.match(r"(\d{1,2}):(\d{2})", str(rv.get("start") or ""))
        if ms_:
            st = t.replace(hour=int(ms_.group(1)), minute=int(ms_.group(2)))
            if st > t:
                st -= dt.timedelta(days=1)
        rows.append({"id": d.get("id") or os.path.basename(p)[:-3], "beat": str(d.get("beat") or "").strip('"'),
                     "start": st, "t": t, "fam": fam, "tier": d.get("tier") or "-", "owner": d.get("owner") or "-",
                     "stage": d.get("stage") or "-", "eff": eff, "min": mins,
                     "build": fam in {"PLAN", "EXEC", "EXECUTE", "VERIFY", "SKEL", "ATOM", "PLAN-ATOM", "RECIPE"}
                     or (d.get("stage") in {"plan", "execute", "verify"})})

    # FIX-2155-5: SKEL = 16 batch commits, not 85 jobs (85 landing at once inflated speed)
    rows = collapse_skel(rows)
    # FIX-2155-2: tool-computed OUTCOME per job (not reviewer-counted)
    snaps = beat_snapshots(now)
    for x in rows:
        x.update(outcome(x, snaps))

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
        own_r = [x for x in r if x["fam"] not in ("REVIEW-N",) and not x["fam"].startswith("REVIEW")]
        known = [x for x in own_r if x["moved"] is not None]
        oc = {"jobs": len(own_r),
              "landed_in_counted_section_pct": round(100 * sum(x["landed"] for x in own_r) / len(own_r)) if own_r else None,
              "moved_a_row_pct": round(100 * sum(1 for x in known if x["moved"]) / len(known)) if known else None,
              "moved_known_n": len(known),
              # moved=None means unmeasured (no bracketing snapshots), not proven no-outcome
              "no_outcome": sum(1 for x in own_r if not x["landed"] and x["moved"] is False),
              "outcome_unknown": sum(1 for x in own_r if x["moved"] is None)}
        return {"outcome": oc, "review_n_done": len(revn), "review_n_old_rows_effective": sum(x["eff"] == "yes" for x in revn),
                "effective_speed_per_hour": round(len([x for x in r if x["fam"] != "REVIEW-N"]) / hrs * eff_rate, 1) if eff_rate is not None else None,
                "finished": len(r), "per_hour": round(len(r) / hrs, 1), "reviewed": len(rev),
                # FIX-2136 (Hadi 21:33): how much of what finished has a reviewer verdict at all
                "review_coverage_pct": round(100 * len(rev) / max(1, len([x for x in r if x["fam"] != "REVIEW-N"]))) if r else None,
                "effective": len(eff), "effective_pct": round(100 * len(eff) / len(rev)) if rev else None,
                "build_share_pct": round(100 * sum(x["build"] for x in r) / len(r)) if r else None,
                "median_min": ms[len(ms) // 2] if ms else None,
                "families": dict(sorted(fams.items(), key=lambda kv: -kv[1])[:8]),
                "tiers": tiers, "owners": own}

    out = {"generated": now.strftime("%Y-%m-%d %H:%M %Z"), "windows": {k: stats(v) for k, v in wins.items()},
           "machine_checked_not_done": count_status("machine-checked")}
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
        c = live_completeness()   # FIX-2155-1: recompute now; COMPLETENESS.json was up to 30 min stale
        comp = {"t": now.strftime("%Y-%m-%d %H:%M"), "overall": c.get("overall"), "req": c.get("req_overall"),
                "plan_ready": c.get("plan_ready"), "all_rows_met": c.get("all_rows_met"),
                "plan_ready_universe": c.get("plan_ready_universe"),
                "plan_ready_all_files": c.get("plan_ready_all_files"),
                "beats_all_files": c.get("beats_all_files"),
                "plan_ready_canonical": c.get("plan_ready_canonical"),
                "beats_canonical": c.get("beats_canonical"),
                "plan_ready_noncanonical": c.get("plan_ready_noncanonical"),
                "history_writer": "completeness.py only (row 35670)"}
        # ONE WRITER: rolling never appends history. Deltas only vs labelled
        # all_files points; unlabelled legacy points are the old rolling
        # universe (old aliases in) and must not be subtracted from these.
        hist = []
        if os.path.exists(HIST):
            for line in open(HIST):
                try:
                    h = json.loads(line)
                except ValueError:
                    continue
                if h.get("plan_ready_universe") == "all_files":
                    hist.append(h)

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
        for k in ("1h", "3h"):
            if deltas.get(k):
                n = out["windows"][k]["finished"]
                deltas[k]["pts_per_100_jobs"] = round(100 * deltas[k]["overall_pts"] / n, 2) if n else None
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
