"""REV-OPS-AUDITOR-STALE-PICTURE: own census + unseen plants.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/rev-ops-auditor-stale-picture/census.py"""
import json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D
sys.path.insert(0, os.path.expanduser("~/workspace/projects/section-zero-blender/work/ops-auditor-stale-picture"))

# census: rules vs lane rules
rules = [r.__name__ for r in D.RULES]
lane = [r.__name__ for r in D.LANE_RULES]
outside = [n for n in lane if n not in rules]
print(f"source {len(rules)} judged {len(lane)} named_unjudged {len(rules)-len(lane)} difference {len(rules)-len(lane)-(len(rules)-len(lane))} count_outside {len(outside)}")
print("lane_rules", lane)

SK = os.path.expanduser("~/workspace/custom-skills/worker_ops/SKILL.md")
NOW = D.parse_t("2026-12-26T13:00")
def job(i, **kw):
    j = {"id": i, "type": "build", "status": "running", "worker": "abc", "est_min": 10,
         "skills": [SK], "started_at": "2026-12-26T12:55", "unit": "U1",
         "claim_proof": {"scope": "single", "boundary": "fixture; out of scope: all else",
                         "reference": "r", "known_bad": "k", "live_shape": "l"}}
    j.update(kw); return j
def reg(nv, ns):
    jobs = [job(f"U1-V{k}", kind="video") for k in range(nv)] + [job(f"U1-S{k}", kind="system") for k in range(ns)]
    jobs += [job(f"U1-VR{k}", kind="video", status="scheduled") for k in range(3)]
    jobs += [job("U1-SR", kind="system", status="scheduled")]
    return {"focus": {"unit": "U1"}, "jobs": jobs}
def ctx(r, p):
    return {"reg": r, "reg_path": p, "chat": [], "voice_outages": None,
            "dailies": {"items": [{"t": NOW-600}]}, "promises": {}, "state": {},
            "now": NOW, "blender_live": True, "render": {}, "texts": {},
            "ledger": [], "admit": None, "workers": None, "process_review": {}}
fails = []
def check(label, cond, detail=""):
    print(f"{'ok  ' if cond else 'FAIL'} {label} {detail}")
    if not cond: fails.append(label)

with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "jobs.json")
    def write(r):
        with open(p, "w") as fh: json.dump(r, fh)
    lane_f = lambda res: [f for f in res["findings"] if f["rule"] in ("WIP","MIN3","MIX")]
    # G (unseen): partial refill during run (2 video, 2 system) still reports MIX
    write(reg(0,1)); orig = D.RULES[-1]
    D.RULES[-1] = lambda c: (write(reg(2,2)), orig(c))[1]
    try: res = D.run(ctx(reg(0,1), p))
    finally: D.RULES[-1] = orig
    check("G partial refill still MIX", "MIX" in {f['rule'] for f in lane_f(res)},
          str(sorted({f['rule'] for f in lane_f(res)})))
    # H (unseen): live register wrong shape (JSON list) at report time named
    write(reg(3,2))
    D.RULES[-1] = lambda c: (open(p,"w").write("[1,2]"), orig(c))[1]
    try: res = D.run(ctx(reg(3,2), p))
    finally: D.RULES[-1] = orig
    errs = [f for f in res["findings"] if f["rule"]=="RULE-ERROR"]
    check("H wrong-shape live register named", bool(errs), str([f['evidence'][:70] for f in errs]))
    # I (unseen): register flips on every recheck read; bound terminates, no hang
    write(reg(3,2)); flips = [0]
    real_live = D._live_reg
    def flip_live(c):
        flips[0] += 1
        write(reg(3,2) if flips[0] % 2 else reg(0,1))
        return real_live(c)
    D._live_reg = flip_live
    try: res = D.run(ctx(reg(3,2), p))
    finally: D._live_reg = real_live
    check("I flipping register terminates bounded", flips[0] <= 12, f"live_reads {flips[0]}")
print("CENSUS", "FAIL" if fails else "PASS", fails)
sys.exit(1 if fails else 0)
