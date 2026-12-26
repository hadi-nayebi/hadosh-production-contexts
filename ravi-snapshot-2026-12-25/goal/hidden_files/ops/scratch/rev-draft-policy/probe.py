import sys, json, copy
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import render_policy as rp, jobsdb
live = jobsdb.read()
def reg_with(*jobs, locked=({"unit":1,"name":"Unit 1"},)):
    r = {"jobs": list(jobs), "deliverables": {"locked_units": list(locked)}}
    return r
res = []
def case(name, expect_codes, reg, render=None, live_b=False, promises=None):
    got = sorted(c for c,*_ in rp.findings(reg, render, live_b, promises))
    ok = got == sorted(expect_codes)
    res.append(ok); print(("OK  " if ok else "HOLE"), name, "got", got, "want", sorted(expect_codes))
base = dict(type="build", status="running", unit="U3", est_min=30)
# 1 chunk-named final render of unlocked unit (natural per-chunk id)
for jid in ("RENDER-U3-C1", "DRAFT-U3-C1", "U3-DRAFT-C2", "RENDER-U3-FINAL"):
    case(f"final, unlocked U3, id {jid}, no marker", ["UNLOCKED"], reg_with(dict(base, id=jid, render_kind="final")))
# 2 chunk-named job with render_kind but no kind recognised -> at least named
case("render_kind 'Final' on RENDER-U3-C1", ["UNLOCKED"], reg_with(dict(base, id="RENDER-U3-C1", render_kind="Final")))
# 3 superseded / cancelled full estimate on a stopped final
J = dict(id="RENDER-U2", type="build", unit="U2", status="done", render_kind="final",
         policy_exception={"by":"Hadi","at":"x","allow":"pass_a"})
for st in ("superseded", "cancelled", "Superseded "):
    pr = {"items":[{"id":"P-FULL","kind":"estimate","status":st,"tracks":"render","job":"RENDER-U2"}]}
    case(f"estimate status {st!r} on stopped final", [], reg_with(J), promises=pr)
pr = {"items":[{"id":"P-FULL","kind":"estimate","status":"open","tracks":"render","job":"RENDER-U2"}]}
case("estimate open on stopped final (control)", ["ESTOPEN"], reg_with(J), promises=pr)
# 4 pass B running while register says done
render = {"job":"RENDER-U2","total":2748,"odd_done":1374}
case("register done, blender live after pass A", ["PASSB"], reg_with(J), render=render, live_b=True)
# 5 control: live register silent apart from ESTOPEN
livepr = json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/promises.json'))
print("LIVE", [c for c,*_ in rp.findings(live, None, False, livepr)])
# 6 Unit 1 queued final valid -> silent
q = dict(id="RENDER-U1-FINAL", type="build", unit="U1", status="held", hold="final queue", render_kind="final", final_queue=True, admission_role="render")
case("queued final for locked U1 (marker)", [], reg_with(q))
q2 = dict(q, id="RENDER-U1")
case("queued final for locked U1 (grammar id)", [], reg_with(q2))
print(f"{sum(res)}/{len(res)} as expected")
