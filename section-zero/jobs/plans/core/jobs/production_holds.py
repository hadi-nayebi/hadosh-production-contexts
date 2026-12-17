#!/usr/bin/env python3
"""production_holds.py — one source for "this graduated type may not make production right now".

File: plans/job_types/_plan_jobs/production_holds.json
  {"holds": [{"type": "PDF-PANEL-IMAGE", "status": "active", "reason": "...", "release_condition": "...",
              "agreed_by": ["ravi"], "noema_view": "owed", "since": "..."}]}
A hold binds run_kind production only. Test rounds and calibration instances (id contains "-CAL") stay
offered: calibration is how a hold is lifted. Released = status "released" (kept for history)
carrying release_agreed_by with both leads, release_condition and non-empty release_evidence;
a bare status flip is malformed, not a release (queueR376: the reader freed production on
{"status": "released"} alone, one lead, or no evidence — the C173 flip shape). Duplicate type
entries are malformed too. Missing file = no holds. Unreadable/malformed file = fail closed:
every production instance refused (a broken hold file must never silently release a hold).
Readers: mint_followons.plan() (no new production of a held type), lane_wake.pick() (CLAIMABLE
production of a held type not offered), jobs.mint() (ad-hoc production mints of a held type refused).
Deviation C173 (Hadi 2026-12-16 12:53 + 13:54); agreed by Noema n-2210.
Tests: `production_holds.py` (reader, 11 cases); `production_holds.py --selftest-mint [jobs.py]` (engine mint hook, 4 cases;
FAILS on a jobs.py without the hook).
"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
HOLDS = os.path.join(HERE, "..", "..", "job_types", "_plan_jobs", "production_holds.json")
BROKEN = "__broken__"

def load(path=None):
    """{type: entry} of active holds; {BROKEN: why} if the file exists but cannot be read."""
    p = path or os.environ.get("SZ_PRODUCTION_HOLDS") or HOLDS
    if not os.path.exists(p): return {}
    try:
        doc = json.load(open(p))
        out = {}
        seen = set()
        for h in doc["holds"]:
            t = h["type"]
            if t in seen:
                return {BROKEN: f"{os.path.basename(p)} duplicate hold for {t}: production refused (fail closed)"}
            seen.add(t)
            if h.get("status", "active") != "released":
                out[t] = h
                continue
            agreed = h.get("release_agreed_by") or h.get("agreed_by") or []
            if not (isinstance(agreed, list) and {"ravi", "noema"} <= set(agreed)
                    and str(h.get("release_condition") or "").strip()
                    and str(h.get("release_evidence") or "").strip()):
                return {BROKEN: f"{os.path.basename(p)} released hold {t} lacks both-lead "
                                f"release_agreed_by/release_condition/release_evidence: "
                                f"production refused (fail closed)"}
        return out
    except Exception as e:
        return {BROKEN: f"{os.path.basename(p)} unreadable ({type(e).__name__}): production refused (fail closed)"}

def is_cal(iid):
    return "-CAL" in str(iid or "")

def why_held(type_id, run_kind, iid, holds):
    """None if allowed, else the reason. Only production of a held type (non-CAL) is held."""
    if (run_kind or "test") != "production" or is_cal(iid): return None
    if BROKEN in holds: return holds[BROKEN]
    h = holds.get(type_id)
    if not h: return None
    return (f"production hold on {type_id}: {h.get('reason', '')} — released when {h.get('release_condition', '?')} "
            f"(agreed_by {h.get('agreed_by')}, noema_view {h.get('noema_view', '?')})")

def selftest():
    import tempfile
    d = tempfile.mkdtemp(); ok = 0
    p = os.path.join(d, "h.json")
    assert load(p) == {}; ok += 1                                                    # 1 no file = no holds
    rel = {"status": "released", "release_agreed_by": ["ravi", "noema"],
           "release_condition": "scored non-maker, both agree", "release_evidence": "CAL scored 90"}
    json.dump({"holds": [{"type": "T", "reason": "cal", "release_condition": "both agree", "agreed_by": ["ravi"]},
                         dict(rel, type="U")]}, open(p, "w"))
    H = load(p)
    assert set(H) == {"T"}; ok += 1                                                  # 2 released holds ignored
    assert "production hold on T" in why_held("T", "production", "T-U6S1-ravi-PROD", H); ok += 1   # 3 production held
    assert why_held("T", "test", "T-U6S1-ravi-R4", H) is None; ok += 1               # 4 test round offered
    assert why_held("T", "production", "T-U4S1-ravi-CAL", H) is None; ok += 1        # 5 calibration offered
    assert why_held("U", "production", "U-PROD", H) is None; ok += 1                 # 6 released type free
    open(p, "w").write("{not json")
    assert "fail closed" in why_held("X", "production", "X-PROD", load(p)); ok += 1  # 7 broken file refuses all production
    for bad in ({"type": "T", "status": "released"},                                  # 8 bare flip refuses
                dict(rel, type="T", release_agreed_by=["ravi"]),                      # 9 one lead refuses
                dict(rel, type="T", release_evidence="")):                            # 10 no evidence refuses
        json.dump({"holds": [bad]}, open(p, "w"))
        assert "fail closed" in why_held("T", "production", "T-PROD", load(p)), bad; ok += 1
    json.dump({"holds": [{"type": "T", "status": "active"}, dict(rel, type="T")]}, open(p, "w"))
    assert "duplicate hold" in why_held("T", "production", "T-PROD", load(p)); ok += 1  # 11 duplicate type refuses
    print(f"production_holds selftest PASS {ok}/11")

def selftest_mint(jobs_py=None):
    """Planted: jobs.mint refuses held production, mints test/-CAL, mints after release (fails on an unhooked jobs.py)."""
    import sys, subprocess, tempfile, textwrap
    jobs_py = jobs_py or os.path.join(HERE, "jobs.py")
    d = tempfile.mkdtemp()
    here = os.path.dirname(os.path.abspath(jobs_py))
    ph = os.path.abspath(__file__)
    work = os.path.join(d, "eng"); os.makedirs(work)
    open(os.path.join(work, "jobs.py"), "w").write(open(jobs_py).read())
    open(os.path.join(work, "production_holds.py"), "w").write(open(ph).read())
    os.makedirs(os.path.join(d, "types", "pdf")); os.makedirs(os.path.join(d, "inst")); os.makedirs(os.path.join(d, "src"))
    open(os.path.join(d, "src", "t.md"), "w").write("x\n")
    open(os.path.join(d, "types", "pdf", "T-HOLD.md"), "w").write(textwrap.dedent("""\
        ---
        type_id: T-HOLD
        version: 3
        kind: atomic
        estimated_minutes: 5
        instance_fill: [objective, source, target_files]
        ---
        # body
        """))
    holds = os.path.join(d, "holds.json")
    json.dump({"holds": [{"type": "T-HOLD", "reason": "calibration", "release_condition": "both agree", "agreed_by": ["ravi"]}]}, open(holds, "w"))
    env = dict(os.environ, JOBS_TYPES_DIR=os.path.join(d, "types"), JOBS_INST_DIR=os.path.join(d, "inst"), SZ_PRODUCTION_HOLDS=holds)
    def mint(iid, rk):
        f = os.path.join(d, iid + ".json")
        json.dump({"instance_id": iid, "objective": "o", "source": [{"path": os.path.join(d, "src", "t.md")}],
                   "target_files": [f"{iid}.md"], "side": "ravi", "run_kind": rk}, open(f, "w"))
        code = "import sys; sys.path.insert(0, %r); import jobs; jobs.TYPES=%r; jobs.INST=%r; print(jobs.mint('T-HOLD', __import__('json').load(open(%r))))" % (
            work, os.path.join(d, "types"), os.path.join(d, "inst"), f)
        r = subprocess.run([sys.executable, "-c", code], cwd=d, env=env, capture_output=True, text=True)
        return r.returncode, (r.stdout + r.stderr)
    ok = 0
    rc, out = mint("T-HOLD-U6S1-ravi-PROD", "production")
    assert rc != 0 and "production hold on T-HOLD" in out, out; ok += 1       # 1 held production mint refused
    rc, out = mint("T-HOLD-U4S1-ravi-CAL", "test"); assert rc == 0, out; ok += 1   # 2 calibration mint ok
    rc, out = mint("T-HOLD-U6S1-ravi-R9", "test"); assert rc == 0, out; ok += 1    # 3 test round mint ok
    json.dump({"holds": [{"type": "T-HOLD", "status": "released",
                          "release_agreed_by": ["ravi", "noema"],
                          "release_condition": "scored non-maker, both agree",
                          "release_evidence": "CAL scored 90"}]}, open(holds, "w"))
    rc, out = mint("T-HOLD-U6S2-ravi-PROD", "production"); assert rc == 0, out; ok += 1  # 4 released hold: production mints
    print(f"jobs mint hold test PASS {ok}/4")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest-mint": selftest_mint(sys.argv[2] if len(sys.argv) > 2 else None)
    else: selftest()
