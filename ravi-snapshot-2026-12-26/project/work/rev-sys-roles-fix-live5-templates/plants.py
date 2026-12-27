"""Reviewer plants for REV-SYS-ROLES-FIX-LIVE5-TEMPLATES."""
import copy, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import focus
focus.STAGE_LIMITS_APPROVED = True

def daily(**kw):
    d = {"id": "DAILY-U3-C9", "type": "build", "kind": "video", "unit": "U3",
         "status": "scheduled", "preview_delivery": True, "depends_on": [],
         "claim_proof": {"scope": "single", "boundary": "the daily; out of scope: film"}}
    d.update(kw); return d

def reg(n, d=None):
    jobs = [d or daily()]
    for i in range(n):
        jobs.append({"id": f"B{i}", "type": "build", "kind": "video",
                     "unit": "U3", "status": "code-done"})
    return {"focus": {"allowed_units": ["U3"], "unit": "U3"}, "jobs": jobs}

fails = []
def show(label, r):
    try:
        pv = focus.preview_state(r)
        print(f"{label}: state={pv['state']} evidence={pv['evidence']!r} order={pv['order']}")
        return pv
    except Exception as e:
        fails.append(f"{label}: raised {type(e).__name__}: {e}")
        print(f"{label}: RAISED {type(e).__name__}: {e}")
        return None

# 1 vocab-outside type, claim complete: gated_ready excludes; what order?
pv = show("vocab-outside type build+review", reg(0, daily(type="build+review")))
if pv and "launch DAILY-U3-C9 and send" in pv["order"]:
    fails.append("vocab-outside daily launch-ordered")
# 2 review-type daily at full column: reviews always allowed
pv = show("review daily awaiting=3", reg(3, daily(type="review")))
if pv and "launch DAILY-U3-C9 and send" not in pv["order"]:
    fails.append("review daily not launch-ordered at full column")
# 3 claim-blocked + full column: no build launch either way
d = daily(request="H999"); del d["claim_proof"]
pv = show("claim-blocked awaiting=3", reg(3, d))
if pv and "launch DAILY-U3-C9 and send" in pv["order"]:
    fails.append("claim-blocked+full launch-ordered")
# 4 malformed claim_proof shapes on request-bearing daily
for label, cp in [("claim str", "yes"), ("claim list", []), ("claim scope dict", {"scope": {}, "boundary": "x; out of scope: y"}),
                  ("claim boundary int", {"scope": "single", "boundary": 7})]:
    pv = show(label, reg(0, daily(request="H999", claim_proof=cp)))
    if pv and "launch DAILY-U3-C9 and send" in pv["order"]:
        fails.append(f"{label}: launch-ordered")
# 5 code-done daily itself (awaiting its own review counts?)
pv = show("code-done daily", reg(0, daily(status="code-done")))
# 6 type shapes: list / dict / None present
for label, t in [("type list", ["build"]), ("type dict", {"x": 1}), ("type None", None), ("type absent", Ellipsis)]:
    d = daily()
    if t is Ellipsis: del d["type"]
    else: d["type"] = t
    pv = show(label, reg(0, d))
    if pv and t is not Ellipsis and "launch DAILY-U3-C9 and send" in pv["order"]:
        fails.append(f"{label}: launch-ordered")
# 7 live register preview_state
import json
live = json.load(open(os.path.join(OPS, "jobs.json")))
pv = show("live register", live)
print("live awaiting:", focus.awaiting_review_count(live))

print("PLANT FAILS:", fails if fails else "none")
print("PLANTS", "FAIL" if fails else "ALL PASS")
sys.exit(1 if fails else 0)
