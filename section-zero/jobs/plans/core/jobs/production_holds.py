#!/usr/bin/env python3
"""production_holds.py — one source for "this graduated type may not make production right now".

File: plans/job_types/_plan_jobs/production_holds.json
  {"holds": [{"type": "PDF-PANEL-IMAGE", "status": "active", "reason": "...", "release_condition": "...",
              "agreed_by": ["ravi"], "noema_view": "owed", "since": "..."}]}
A hold binds run_kind production only. Test rounds and calibration instances (id contains "-CAL") stay
offered: calibration is how a hold is lifted. Released = status "released" (kept for history)
carrying release_condition and an authorising act: Ravi in release_agreed_by with non-empty
release_evidence, OR a non-empty hadi_ruling recorded in the hold (Hadi 2026-12-20 00:44:
old style of working is over; Noema stopped 2026-12-19, so a both-lead release is impossible).
Legacy both-lead release_agreed_by records stay readable (ravi present + evidence satisfies
the Ravi path). Noema alone never releases. The hold's own agreed_by never counts; a bare
status flip is malformed, not a release (queueR376: the reader freed production on
{"status": "released"} alone or no evidence — the C173 flip shape). A reheld entry (reheld_at) additionally needs a
released_at after the rehold: three live C173 entries still carry the superseded
2026-12-16 release fields, so flipping status alone would have released them on stale
evidence (objquest108). Duplicate type
entries are malformed too. Missing file = no holds. Unreadable/malformed file = fail closed:
every production instance refused (a broken hold file must never silently release a hold).
Readers: mint_followons.plan() (no new production of a held type), lane_wake.pick() (CLAIMABLE
production of a held type not offered), jobs.mint() (ad-hoc production mints of a held type refused).
Deviation C173 (Hadi 2026-12-16 12:53 + 13:54); agreed by Noema n-2210.
Tests: `production_holds.py` (reader, 33 cases); `production_holds.py --selftest-mint [jobs.py]` (engine mint hook, 4 cases;
FAILS on a jobs.py without the hook).
"""
import os, json, re
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
HOLDS = os.path.join(HERE, "..", "..", "job_types", "_plan_jobs", "production_holds.json")
BROKEN = "__broken__"

def _no_dup_keys(pairs):
    out = {}
    for k, v in pairs:
        if k in out: raise ValueError(f"duplicate key {k!r}")
        out[k] = v
    return out

def load(path=None):
    """{type: entry} of active holds; {BROKEN: why} if the file exists but cannot be read."""
    env = os.environ.get("SZ_PRODUCTION_HOLDS")
    p = path or env or HOLDS
    if not os.path.exists(p):
        # An explicit env override naming a missing file is a broken pointer,
        # not "no holds": it must never silently release every hold.
        if path is None and env:
            return {BROKEN: f"SZ_PRODUCTION_HOLDS={env} does not exist: production refused (fail closed)"}
        return {}
    try:
        doc = json.load(open(p), object_pairs_hook=_no_dup_keys)
        out = {}
        seen = set()
        for h in doc["holds"]:
            t = h["type"]
            if not isinstance(t, str) or not t.strip() or t != t.strip():
                return {BROKEN: f"{os.path.basename(p)} hold type {t!r} not an exact type id: "
                                "production refused (fail closed)"}
            # Type ids bind case-insensitively: a lowercase "pdf-panel-image"
            # hold entry must bind PDF-PANEL-IMAGE, not silently match nothing.
            key = t.casefold()
            if key in seen:
                return {BROKEN: f"{os.path.basename(p)} duplicate hold for {t}: production refused (fail closed)"}
            seen.add(key)
            status = h.get("status", "active")
            status = status.strip().lower() if isinstance(status, str) else status
            if status not in ("active", "released"):
                return {BROKEN: f"{os.path.basename(p)} hold {t} status {h.get('status')!r} "
                                "not active/released: production refused (fail closed)"}
            if status != "released":
                out[t] = h
                continue
            agreed = h.get("release_agreed_by") or []
            if isinstance(agreed, list):
                agreed = [a.strip().lower() if isinstance(a, str) else a for a in agreed]
            fresh = True
            if h.get("reheld_at"):
                try:
                    fresh = (datetime.fromisoformat(str(h.get("released_at") or ""))
                             > datetime.fromisoformat(str(h["reheld_at"])))
                except ValueError:
                    fresh = False
            ruling = h.get("hadi_ruling")
            ruling = ruling.strip() if isinstance(ruling, str) else ""
            evidence = h.get("release_evidence")
            evidence = evidence.strip() if isinstance(evidence, str) else ""
            # Authorising act (Hadi 2026-12-20 00:44): Ravi + recorded evidence,
            # or a Hadi ruling recorded in the hold. Legacy both-lead records
            # pass via the Ravi path; Noema alone never releases.
            authorised = bool(ruling) or (isinstance(agreed, list)
                                          and "ravi" in agreed and bool(evidence))
            if not (authorised
                    and isinstance(h.get("release_condition"), str)
                    and h["release_condition"].strip() and fresh):
                return {BROKEN: f"{os.path.basename(p)} released hold {t} lacks Ravi "
                                f"release_agreed_by + release_evidence, or a hadi_ruling, "
                                f"plus release_condition or a "
                                f"released_at after its rehold: "
                                f"production refused (fail closed)"}
        return out
    except Exception as e:
        return {BROKEN: f"{os.path.basename(p)} unreadable ({type(e).__name__}): production refused (fail closed)"}

def is_cal(iid):
    # CAL is the final token (-CAL, -CAL7, -CAL7-R redo), not a substring or a
    # mid-id segment: -CALENDAR and -CAL-PROD must not slip the hold as
    # "calibration" (live CAL ids all end -CAL<digits>[-R]).
    return bool(re.search(r"-CAL\d*(?:-R)?$", str(iid or "")))

def why_held(type_id, run_kind, iid, holds):
    """None if allowed, else the reason. Only production of a held type (non-CAL) is held."""
    rk = run_kind.strip().lower() if isinstance(run_kind, str) else ("" if run_kind is None else None)
    # Absent/empty run_kind keeps the legacy test default; a present but
    # unreadable kind ("prod", numeric) reads as production for hold
    # purposes (fail closed), never a free pass past an active hold.
    if rk in ("", "test") or is_cal(iid): return None
    if BROKEN in holds: return holds[BROKEN]
    h = next((v for k, v in holds.items()
              if isinstance(k, str) and isinstance(type_id, str)
              and k.casefold() == type_id.strip().casefold()), None)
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
                dict(rel, type="T", release_agreed_by=["noema"]),                     # 9 noema alone refuses
                dict(rel, type="T", release_evidence="")):                            # 10 no evidence refuses
        json.dump({"holds": [bad]}, open(p, "w"))
        assert "fail closed" in why_held("T", "production", "T-PROD", load(p)), bad; ok += 1
    json.dump({"holds": [{"type": "T", "status": "active"}, dict(rel, type="T")]}, open(p, "w"))
    assert "duplicate hold" in why_held("T", "production", "T-PROD", load(p)); ok += 1  # 11 duplicate type refuses
    json.dump({"holds": [dict(rel, type="T", agreed_by=["ravi", "noema"],
                               release_agreed_by=None)]}, open(p, "w"))
    assert "fail closed" in why_held("T", "production", "T-PROD", load(p)); ok += 1   # 12 hold agreed_by is not release agreement
    stale = dict(rel, type="T", released_at="2026-12-16T23:47-05:00",
                 reheld_at="2026-12-17T00:12-05:00")
    json.dump({"holds": [stale]}, open(p, "w"))
    assert "fail closed" in why_held("T", "production", "T-PROD", load(p)); ok += 1   # 13 bare flip of reheld entry, stale release fields
    json.dump({"holds": [dict(stale, released_at="2026-12-17T09:00-05:00")]}, open(p, "w"))
    assert load(p) == {}; ok += 1                                                      # 14 fresh release after rehold frees
    json.dump({"holds": [{"type": " T ", "status": "active"}]}, open(p, "w"))
    assert "fail closed" in why_held("T", "production", "T-PROD", load(p)); ok += 1   # 15 whitespace type cannot evade by mismatch
    H = {"T": {"reason": "cal"}}
    assert why_held("T", "production", "T-U6-ravi-CALENDAR-PROD", H); ok += 1          # 16 -CALENDAR is not calibration
    assert why_held("T", "Production", "T-PROD", H); ok += 1                           # 17 run_kind case cannot evade
    assert why_held("T", "production", "T-U2-ravi-CAL7", H) is None; ok += 1           # 18 -CAL7 still calibration
    json.dump({"holds": [{"type": "t", "status": "active", "reason": "cal"}]}, open(p, "w"))
    assert why_held("T", "production", "T-PROD", load(p)); ok += 1                     # 19 lowercase hold type still binds
    open(p, "w").write('{"holds": [{"type": "T", "status": "active"}], "holds": []}')
    assert "fail closed" in why_held("T", "production", "T-PROD", load(p)); ok += 1    # 20 duplicate top-level key refuses
    open(p, "w").write('{"holds": [{"type": "T", "status": "active", "status": "released",'
                       ' "release_agreed_by": ["ravi", "noema"], "release_condition": "x",'
                       ' "release_evidence": "y"}]}')
    assert "fail closed" in why_held("T", "production", "T-PROD", load(p)); ok += 1    # 21 duplicate entry key refuses
    assert why_held("T", "prod", "T-PROD", H); ok += 1                                # 22 garbage run_kind fails closed
    assert why_held("T", 7, "T-PROD", H); ok += 1                                     # 23 numeric run_kind fails closed
    assert why_held("t", "production", "T-PROD", H); ok += 1                          # 24 caller type case still binds
    assert why_held("T", "production", "T-U6-ravi-CAL-PROD", H); ok += 1              # 25 mid-id -CAL- is not calibration
    assert why_held("T", "production", "T-U2-ravi-CAL7-R", H) is None; ok += 1        # 26 -CAL7-R redo still calibration
    json.dump({"holds": [dict(rel, type="T", status=" Released ",
                               release_agreed_by=["Ravi", "Noema"])]}, open(p, "w"))
    assert load(p) == {}; ok += 1                                                      # 27 honest release binds case/pad
    os.environ["SZ_PRODUCTION_HOLDS"] = os.path.join(d, "missing.json")
    try: assert BROKEN in load(); ok += 1                                              # 28 env override to missing file refuses
    finally: del os.environ["SZ_PRODUCTION_HOLDS"]
    json.dump({"holds": [dict(rel, type="T", release_agreed_by=["ravi"])]}, open(p, "w"))
    assert load(p) == {}; ok += 1                                                      # 29 ravi + evidence releases (2026-12-20 rule)
    json.dump({"holds": [dict(rel, type="T", release_agreed_by=["ravi"],
                               release_evidence="  ")]}, open(p, "w"))
    assert "fail closed" in why_held("T", "production", "T-PROD", load(p)); ok += 1   # 30 ravi without evidence refuses
    json.dump({"holds": [{"type": "T", "status": "released",
                          "release_condition": "hadi ruled",
                          "hadi_ruling": "Hadi 2026-12-20: release it"}]}, open(p, "w"))
    assert load(p) == {}; ok += 1                                                      # 31 hadi ruling releases
    json.dump({"holds": [dict(rel, type="T", release_agreed_by=[],
                               hadi_ruling="   ")]}, open(p, "w"))
    assert "fail closed" in why_held("T", "production", "T-PROD", load(p)); ok += 1   # 32 empty ruling is no ruling
    json.dump({"holds": [{"type": "T", "status": "released",
                          "hadi_ruling": "Hadi 2026-12-20: release it"}]}, open(p, "w"))
    assert "fail closed" in why_held("T", "production", "T-PROD", load(p)); ok += 1   # 33 ruling still needs release_condition recorded
    print(f"production_holds selftest PASS {ok}/33")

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
    # jobs.py imports sibling modules (mint_input_gate, ...): copy them too,
    # else the planted mint dies on import, not on the hold.
    import glob as _glob, shutil as _sh
    for _sib in _glob.glob(os.path.join(here, "*.py")):
        _dst = os.path.join(work, os.path.basename(_sib))
        if not os.path.exists(_dst): _sh.copyfile(_sib, _dst)
    os.makedirs(os.path.join(d, "types", "pdf")); os.makedirs(os.path.join(d, "inst")); os.makedirs(os.path.join(d, "src"))
    open(os.path.join(d, "src", "t.md"), "w").write("x\n")
    open(os.path.join(d, "types", "pdf", "T-HOLD.md"), "w").write(textwrap.dedent("""\
        ---
        type_id: T-HOLD
        version: 3
        kind: atomic
        children: []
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
    # Drain the fixture's open copies: the backlog freeze (cap 2 open/side)
    # would otherwise refuse case 4 for a reason unrelated to the hold.
    for _f in _glob.glob(os.path.join(d, "inst", "**", "*"), recursive=True):
        if os.path.isfile(_f): os.remove(_f)
    json.dump({"holds": [{"type": "T-HOLD", "status": "released",
                          "release_agreed_by": ["ravi"],
                          "release_condition": "scored non-maker, both agree",
                          "release_evidence": "CAL scored 90"}]}, open(holds, "w"))
    rc, out = mint("T-HOLD-U6S2-ravi-PROD", "production"); assert rc == 0, out; ok += 1  # 4 released hold: production mints
    print(f"jobs mint hold test PASS {ok}/4")

if __name__ == "__main__":
    import sys
    if sys.argv[1:] == []: selftest()
    elif sys.argv[1] == "--selftest-mint" and len(sys.argv) <= 3:
        selftest_mint(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        print("usage: production_holds.py [--selftest-mint [jobs.py]]", file=sys.stderr); sys.exit(2)
