"""Reviewer own plants for REV-SYS-MIX-STALE. Read-only: temp files only,
live register/pins/delivery untouched. Run from PROJ:
python3 work/rev-sys-mix-stale/plants.py"""
import json, os, sys, tempfile
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D

SK = os.path.expanduser("~/workspace/custom-skills/worker_ops/SKILL.md")
fails = []

def job(i, **kw):
    j = {"id": i, "type": "build", "status": "running", "worker": "abc",
         "est_min": 10, "skills": [SK], "started_at": "2026-12-25T01:55",
         "unit": "U1",
         "claim_proof": {"scope": "single",
                         "boundary": "fixture job only; out of scope: everything else",
                         "reference": "fixture reference",
                         "known_bad": "fixture known bad",
                         "live_shape": "fixture live shape"}}
    j.update(kw)
    return j

def reg(n_vid=3, n_sys=2, ready_sys=0, ready_vid=0, extra=()):
    jobs = [job(f"U1-V{k}", kind="video") for k in range(n_vid)]
    jobs += [job(f"U1-S{k}", kind="system") for k in range(n_sys)]
    jobs += [job(f"U1-RS{k}", kind="system", status="scheduled")
             for k in range(ready_sys)]
    jobs += [job(f"U1-RV{k}", kind="video", status="scheduled")
             for k in range(ready_vid)]
    jobs += list(extra)
    return {"focus": {"unit": "U1"}, "jobs": jobs}

def mix(snap, live, **ctxkw):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "jobs.json")
        if isinstance(live, bytes):
            open(p, "wb").write(live)
        elif live is not None:
            open(p, "w").write(live if isinstance(live, str)
                               else json.dumps(live))
        ctx = {"reg": snap, "reg_path": p, "process_review": {}}
        ctx.update(ctxkw)
        return D.r_mix(ctx)

def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)

def subj(findings, s):
    return [f for f in findings if f.get("subject") == s]

# 1 stale-short (0 sys) / live-full (3 sys): silent both lanes
check("stale-short live-full silent",
      mix(reg(n_sys=0), reg(n_sys=3)) == [])
# 2 stale-full / live-short (1 sys) + ready: fires naming ready
got = subj(mix(reg(n_sys=2), reg(n_sys=1, ready_sys=1)), "system")
check("stale-full live-short fires naming ready",
      len(got) == 1 and "U1-RS0" in got[0]["order"], str(got))
# 3 video lane also live: snapshot full, live 1 vid + ready vid
got = subj(mix(reg(n_vid=3), reg(n_vid=1, ready_vid=1)), "video")
check("video stale-full live-short fires naming ready",
      len(got) == 1 and "U1-RV0" in got[0]["order"], str(got))
# 4 live empty jobs: fires (judged, not defaulted silent)
got = mix(reg(), {"jobs": []})
check("live empty jobs fires both lanes",
      len(subj(got, "system")) == 1 and len(subj(got, "video")) == 1, str(got))
# 5 ctx without snapshot reg at all: live alone suffices
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "jobs.json")
    json.dump(reg(), open(p, "w"))
    check("no snapshot reg, live full silent",
          D.r_mix({"reg_path": p, "process_review": {}}) == [])
# 6 hostile live registers refuse by name
for name, live in [("directory", "DIR"), ("empty file", ""),
                   ("binary garbage", b"\xff\xfe\x00{"),
                   ("top-level number", "42"), ("top-level null", "null"),
                   ("jobs string", '{"jobs": "x"}'),
                   ("entry list", '{"jobs": [[]]}'),
                   ("entry null", '{"jobs": [null]}')]:
    try:
        if live == "DIR":
            D.r_mix({"reg": reg(), "reg_path": tempfile.gettempdir(),
                     "process_review": {}})
        else:
            mix(reg(), live)
        check(f"hostile {name} refuses by name", False, "no refusal")
    except Exception as e:
        check(f"hostile {name} refuses by name",
              "live register" in str(e), repr(e))
# 7 nonsense field values judged, no crash, fires
got = mix(reg(), {"focus": {"unit": "U1"}, "jobs": [{"x": 1}, {}]})
check("nonsense fields judged fires", len(got) >= 1, str(got))
# 8 traced problem reads live register both directions
pr = {"problems": [{"problem": "traced thing", "evidence": "ev",
                    "job": "SYS-X"}]}
live_has = reg(n_sys=0, extra=[job("SYS-X", kind="system",
                                   status="code-done")])
got = subj(mix(reg(n_sys=0), live_has, process_review=pr), "system")
check("traced job in live only: no traced order",
      len(got) == 1 and "traced thing" not in got[0]["order"], str(got))
snap_has = reg(n_sys=0, extra=[job("SYS-X", kind="system",
                                   status="code-done")])
got = subj(mix(snap_has, reg(n_sys=0), process_review=pr), "system")
check("traced job in snapshot only: traced order fires",
      len(got) == 1 and "traced thing" in got[0]["order"], str(got))
# 9 run() converts refusal to loud RULE-ERROR, no MIX launch order
orig_track = D.track
D.track = lambda res, ctx: None
try:
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "jobs.json")
        open(p, "w").write("{nope")
        ctx = {"reg": reg(n_sys=0), "reg_path": p, "chat": [],
               "dailies": {}, "promises": {}, "state": {}, "now": 0,
               "blender_live": False, "render": {}, "texts": {},
               "ledger": [], "admit": None, "process_review": {}}
        res = D.run(ctx)
    rules = [f["rule"] for f in res["findings"]]
    check("run(): hostile live -> RULE-ERROR, no MIX",
          "RULE-ERROR" in rules and "MIX" not in rules, str(rules))
finally:
    D.track = orig_track
# 10 documented fallbacks / unnamed shapes (recorded, triaged in review)
for name, path in [("reg_path ''", ""), ("reg_path 0", 0),
                   ("reg_path False", False), ("reg_path []", [])]:
    got = D.r_mix({"reg": reg(n_sys=0), "reg_path": path,
                   "process_review": {}})
    print(f"NOTE {name}: falls back to snapshot, system findings="
          f"{len(subj(got, 'system'))}")
try:
    D.r_mix({"reg": reg(), "reg_path": 123, "process_review": {}})
    print("NOTE reg_path 123: no refusal")
except Exception as e:
    print(f"NOTE reg_path 123: {type(e).__name__}: {e}")
# 11 mutation bite: pre-fix behaviour (judge snapshot) flips 1 and 2
orig = D._live_reg
D._live_reg = lambda ctx: ctx["reg"]
try:
    check("mutation bite stale-short fires under snapshot judging",
          len(subj(mix(reg(n_sys=0), reg(n_sys=3)), "system")) == 1)
    check("mutation bite stale-full silent under snapshot judging",
          subj(mix(reg(n_sys=2), reg(n_sys=1, ready_sys=1)), "system") == [])
finally:
    D._live_reg = orig

print("ALL PASS" if not fails else f"FAILURES {fails}")
sys.exit(1 if fails else 0)
