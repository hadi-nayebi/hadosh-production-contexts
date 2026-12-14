#!/usr/bin/env python3
"""lane_filter_inject.py — condition-aware job filter (lane_queue successor prototype).

Hadi 2026-12-14 15:42 EST: filtering scripts should compute dials and INJECT
conditional instructions into their output alongside the job list, so the
instruction layer a worker receives changes with conditions. Thresholds are
data (THRESHOLDS), tuned over time from hourly-ledger outcomes (v24/v25).

Input jobs: dicts with expanded front matter:
  id, category(film|proof|review|hygiene), status, film_delta, depends_on,
  seal, born_at, claimed_at, redo_of, age_h
Dials: pending by category, backlog (done-unreviewed) size/slope/oldest, ravi_lag_m.
Output: {dials, instructions:[...], jobs:[claimable sorted]}.
"""
import json, sys

THRESHOLDS = {  # tuned from ledger outcomes; change = hypothesis (v24)
    "backlog_max": 10, "backlog_slope_max": 0, "backlog_oldest_max_h": 1.0,
    "pending_film_high": 5, "lag_max_m": 10, "hygiene_share_max": 1/3,
}

def dials(jobs, ravi_lag_m=0, backlog_slope=0):
    pend = {}
    for j in jobs:
        if j["status"] == "pending":
            pend[j["category"]] = pend.get(j["category"], 0) + 1
    unrev = [j for j in jobs if j["status"] == "done-unreviewed"]
    return {"pending_by_category": pend, "backlog": len(unrev),
            "backlog_slope": backlog_slope,
            "backlog_oldest_h": max([j.get("age_h", 0) for j in unrev], default=0),
            "ravi_lag_m": ravi_lag_m}

def inject(d, t=THRESHOLDS):
    ins = []
    if d["ravi_lag_m"] > t["lag_max_m"]:
        ins.append("COMM REPAIR FIRST: read+answer Ravi newest before claiming production")
    if d["backlog"] > t["backlog_max"] or d["backlog_slope"] > t["backlog_slope_max"] \
       or d["backlog_oldest_h"] > t["backlog_oldest_max_h"]:
        ins.append("REVIEWS ONLY: mint nothing, claim oldest done-unreviewed, production idle")
    elif d["pending_by_category"].get("film", 0) >= t["pending_film_high"]:
        ins.append("EXECUTE: claim oldest unblocked film job; Reviews holds slope<=0")
    else:
        ins.append("BALANCED: claim oldest unblocked by category priority film>proof>review")
    total = sum(d["pending_by_category"].values()) or 1
    if d["pending_by_category"].get("hygiene", 0) / total > t["hygiene_share_max"]:
        ins.append("HYGIENE CAP: hygiene >1/3 pending — do not claim hygiene this wake")
    ins.append("CLAIM TEST: state film_delta + named gap before claiming, or do not claim")
    ins.append("SEAL: job incomplete until delivery sealed per type schema (v27)")
    return ins

def run(jobs, ravi_lag_m=0, backlog_slope=0):
    d = dials(jobs, ravi_lag_m, backlog_slope)
    claimable = sorted([j for j in jobs if j["status"] == "pending" and not j.get("depends_on")],
                       key=lambda j: -j.get("age_h", 0))
    return {"dials": d, "instructions": inject(d),
            "jobs": [j["id"] for j in claimable]}

def _job(i, cat, status, age=0.5, dep=None):
    return {"id": i, "category": cat, "status": status, "film_delta": "x",
            "depends_on": dep, "seal": None, "born_at": "t0", "claimed_at": None,
            "redo_of": None, "age_h": age}

def selftest():
    cases = []
    # A: backlog pileup -> REVIEWS ONLY
    jobs = [_job(f"r{i}", "review", "done-unreviewed", 2) for i in range(15)] + \
           [_job("f1", "film", "pending")]
    out = run(jobs, backlog_slope=5); cases.append(("A backlog", out))
    assert any("REVIEWS ONLY" in s for s in out["instructions"])
    # B: film pending high, backlog low -> EXECUTE
    jobs = [_job(f"f{i}", "film", "pending") for i in range(8)]
    out = run(jobs); cases.append(("B film-high", out))
    assert any(s.startswith("EXECUTE") for s in out["instructions"])
    assert not any("REVIEWS ONLY" in s for s in out["instructions"])
    # C: Ravi lag -> COMM REPAIR FIRST (first instruction)
    out = run([_job("f1", "film", "pending")], ravi_lag_m=45); cases.append(("C lag", out))
    assert out["instructions"][0].startswith("COMM REPAIR FIRST")
    # D: hygiene flood -> cap instruction; depends_on excluded from claimable
    jobs = [_job(f"h{i}", "hygiene", "pending") for i in range(6)] + \
           [_job("f1", "film", "pending", dep="missing-input")]
    out = run(jobs); cases.append(("D hygiene", out))
    assert any("HYGIENE CAP" in s for s in out["instructions"]) and "f1" not in out["jobs"]
    for name, o in cases:
        print(name, json.dumps(o["dials"]), "=>", o["instructions"][0])
    print("selftest OK 4/4: different dials -> different injected instructions")
    return 0

if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    data = json.load(sys.stdin)
    print(json.dumps(run(data["jobs"], data.get("ravi_lag_m", 0),
                         data.get("backlog_slope", 0)), indent=1))
