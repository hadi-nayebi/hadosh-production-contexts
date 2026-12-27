"""Probe: preview_state daily launch order vs the review gate.

Ready daily (scheduled, deps done, no trigger) beside N code-done builds
awaiting review. At N >= REVIEW_CAP the launch order must not order a
build launch (reviews first); below cap it must stand. A claim-blocked
daily (video build, request, no claim_proof) must not be launch-ordered
either -- gated_ready is the one launch permission.
"""
import copy
import os
import sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import focus  # noqa: E402

focus.STAGE_LIMITS_APPROVED = True


def reg(n_awaiting, daily=None):
    jobs = [daily or {
        "id": "DAILY-U3-C9", "type": "build", "kind": "video", "unit": "U3",
        "status": "scheduled", "preview_delivery": True, "depends_on": [],
        "claim_proof": {"scope": "single",
                        "boundary": "the daily; out of scope: film"},
    }]
    for i in range(n_awaiting):
        jobs.append({"id": f"B{i}", "type": "build", "kind": "video",
                     "unit": "U3", "status": "code-done"})
    return {"focus": {"allowed_units": ["U3"], "unit": "U3"}, "jobs": jobs}


fails = []
for n in (0, 2, 3, 4):
    pv = focus.preview_state(reg(n))
    print(f"awaiting={n} state={pv['state']} order={pv['order']}")
    if n >= focus.REVIEW_CAP:
        if "launch DAILY-U3-C9 and send the daily" in pv["order"]:
            fails.append(f"awaiting={n}: build launch ordered at full "
                         "review column")
        if "review" not in pv["order"].lower():
            fails.append(f"awaiting={n}: gated order does not name reviews")
    else:
        if "launch DAILY-U3-C9 and send the daily" not in pv["order"]:
            fails.append(f"awaiting={n}: launch order missing below cap")

# claim-blocked daily: video build carrying a request, no claim_proof
blocked = {"id": "DAILY-U3-C9", "type": "build", "kind": "video",
           "unit": "U3", "status": "scheduled", "preview_delivery": True,
           "depends_on": [], "request": "H999"}
pv = focus.preview_state(reg(0, daily=copy.deepcopy(blocked)))
print(f"claim-blocked state={pv['state']} order={pv['order']}")
if "launch DAILY-U3-C9 and send the daily" in pv["order"]:
    fails.append("claim-blocked daily launch-ordered")
if "claim_proof" not in pv["order"]:
    fails.append("claim-blocked order does not name claim_proof")

# hostile shapes: malformed register pieces must not crash preview_state
for label, r in [
        ("jobs not list", {"focus": {}, "jobs": "nope"}),
        ("daily deps not list", reg(0, daily={
            "id": "DAILY-U3-C9", "type": "build", "status": "scheduled",
            "preview_delivery": True, "depends_on": "B0"})),
        ("awaiting unmeasurable", {"focus": {"allowed_units": ["U3"]},
                                   "jobs": [{"id": "DAILY-U3-C9",
                                             "type": "build",
                                             "status": "scheduled",
                                             "preview_delivery": True,
                                             "depends_on": []}]})]:
    try:
        pv = focus.preview_state(r)
        print(f"hostile {label}: state={pv['state']} order={pv['order']}")
    except Exception as e:  # noqa: BLE001
        fails.append(f"hostile {label}: raised {type(e).__name__}: {e}")

print("PROBE FAILS:", fails if fails else "none")
print("PROBE", "FAIL" if fails else "ALL PASS")
sys.exit(1 if fails else 0)
