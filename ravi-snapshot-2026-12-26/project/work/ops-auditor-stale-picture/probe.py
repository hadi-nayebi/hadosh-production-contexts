"""OPS-AUDITOR-STALE-PICTURE known-bad probe.

Shape (Dec 26 12:56/13:00 EST): auditor picture taken while lanes were
short; Ravi's refill landed <1 min later, before delivery; MIX/MIN3/WIP
false alarms reported anyway. Lane rules must judge the register as it
stands at report time: a refill landed before the report never reports,
a lane emptied before the report still reports, and an unreadable live
register is named, never silently clean.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/ops-auditor-stale-picture/probe.py
"""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D

SK = os.path.expanduser("~/workspace/custom-skills/worker_ops/SKILL.md")
NOW = D.parse_t("2026-12-26T13:00")


def job(i, **kw):
    j = {"id": i, "type": "build", "status": "running", "worker": "abc",
         "est_min": 10, "skills": [SK], "started_at": "2026-12-26T12:55",
         "unit": "U1",
         "claim_proof": {"scope": "single", "boundary": "fixture; out of scope: all else",
                         "reference": "r", "known_bad": "k", "live_shape": "l"}}
    j.update(kw)
    return j


def short():
    # 0 video + 1 system running, ready jobs waiting, 4 awaiting review
    jobs = [job("U1-S0", kind="system")]
    jobs += [job(f"U1-V{k}", kind="video", status="scheduled") for k in range(3)]
    jobs += [job("U1-S1", kind="system", status="scheduled")]
    jobs += [job(f"U1-C{k}", kind="video", status="code-done") for k in range(4)]
    return {"focus": {"unit": "U1"}, "jobs": jobs}


def full():
    jobs = [job(f"U1-V{k}", kind="video") for k in range(3)]
    jobs += [job(f"U1-S{k}", kind="system") for k in range(2)]
    return {"focus": {"unit": "U1"}, "jobs": jobs}


def ctx(reg, path):
    return {"reg": reg, "reg_path": path, "chat": [], "voice_outages": None,
            "dailies": {"items": [{"t": NOW - 600}]}, "promises": {},
            "state": {}, "now": NOW, "blender_live": True, "render": {},
            "texts": {}, "ledger": [], "admit": None, "workers": None,
            "process_review": {}}


def lane(res):
    return [f for f in res["findings"] if f["rule"] in ("WIP", "MIN3", "MIX")]


fails = []


def check(label, cond, detail=""):
    print(f"{'ok  ' if cond else 'FAIL'} {label} {detail}")
    if not cond:
        fails.append(label)


with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "jobs.json")

    def write(reg):
        with open(p, "w") as fh:
            json.dump(reg, fh)

    # A: refill landed after snapshot load, before the run (12:56 shape)
    write(full())
    res = D.run(ctx(short(), p))
    check("A refill-before-run: no lane findings", lane(res) == [],
          str([(f["rule"], f["evidence"][:50]) for f in lane(res)]))

    # B: refill lands DURING the run, after lane rules, before report
    write(short())
    orig = D.r_dead_worker
    def refill_then_orig(c):
        write(full())
        return orig(c)
    D.RULES[-1] = refill_then_orig
    try:
        res = D.run(ctx(short(), p))
    finally:
        D.RULES[-1] = orig
    check("B refill-during-run: no lane findings", lane(res) == [],
          str([(f["rule"], f["evidence"][:50]) for f in lane(res)]))

    # C: real short lanes, no refill: findings still report
    write(short())
    res = D.run(ctx(short(), p))
    rules = {f["rule"] for f in lane(res)}
    check("C real short lane reports WIP+MIN3+MIX",
          {"WIP", "MIN3", "MIX"} <= rules, str(sorted(rules)))

    # D: lanes emptied during the run: shortfall still reports
    write(full())
    def empty_then_orig(c):
        write(short())
        return orig(c)
    D.RULES[-1] = empty_then_orig
    try:
        res = D.run(ctx(full(), p))
    finally:
        D.RULES[-1] = orig
    rules = {f["rule"] for f in lane(res)}
    check("D emptied-during-run reports MIX", "MIX" in rules, str(sorted(rules)))

    # E: live register unreadable at report time: named, never silent clean
    write(full())
    def corrupt_then_orig(c):
        with open(p, "w") as fh:
            fh.write("{nope")
        return orig(c)
    D.RULES[-1] = corrupt_then_orig
    try:
        res = D.run(ctx(full(), p))
    finally:
        D.RULES[-1] = orig
    errs = [f for f in res["findings"] if f["rule"] == "RULE-ERROR"
            and "live register" in f["evidence"]]
    check("E unreadable live register named", bool(errs),
          str([f["evidence"][:60] for f in res["findings"]
               if f["rule"] == "RULE-ERROR"]))

    # F: hermetic ctx (no reg_path) unchanged: snapshot judged as before
    c = ctx(short(), p); del c["reg_path"]
    res = D.run(c)
    rules = {f["rule"] for f in lane(res)}
    check("F no reg_path: snapshot still judged", "MIX" in rules, str(sorted(rules)))

print("PROBE", "FAIL" if fails else "PASS", fails)
sys.exit(1 if fails else 0)
