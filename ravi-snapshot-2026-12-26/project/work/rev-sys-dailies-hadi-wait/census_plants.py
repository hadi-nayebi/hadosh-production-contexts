"""Reviewer census + unseen plants for REV-SYS-DAILIES-HADI-WAIT.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/rev-sys-dailies-hadi-wait/census_plants.py
"""
import copy, json, re, sys
sys.path.insert(0, ".")
import drift_check as D
import focus

reg = json.load(open("jobs.json"))
jobs = reg["jobs"]
OPEN = ("scheduled", "running", "code-done", "waiting_blender_admission")
# Census: open jobs whose id suggests preview/daily/render but which are
# neither a preview_job candidate (preview_delivery true) nor a
# constraint seed -- spellings outside the claimed seed set.
pat = re.compile(r"DAILY|DRAFT|RENDER|PREVIEW", re.I)
outside = [j["id"] for j in jobs if isinstance(j, dict)
           and j.get("status") in OPEN and isinstance(j.get("id"), str)
           and pat.search(j["id"])
           and j.get("preview_delivery") is not True
           and not focus._is_constraint_seed(j)]
print(f"open preview/daily/render-named jobs outside seed set count_outside {len(outside)} {outside}")
from collections import Counter
print("preview_delivery values", Counter(repr(j.get("preview_delivery")) for j in jobs if isinstance(j, dict) and "preview_delivery" in j))
print("render_kind values", Counter(repr(j.get("render_kind")) for j in jobs if isinstance(j, dict) and "render_kind" in j))
ids = [j["id"] for j in jobs if isinstance(j, dict) and isinstance(j.get("id"), str)]
print("duplicate ids", [i for i, c in Counter(ids).items() if c > 1])
print("waiting_on carriers", [(j["id"], j.get("status")) for j in jobs if isinstance(j, dict) and j.get("waiting_on") is not None])

NOW = D.parse_t("2026-12-26T11:38:00-05:00")
SINCE = "2026-12-26T07:33:00-05:00"
def base():
    return [
        {"id": "DAILY-U3-C1", "status": "done", "preview_delivery": True},
        {"id": "U3-GEN-C1", "status": "done"},
        {"id": "U4-AUDIT", "status": "running", "kind": "video"},
        {"id": "LOCK-U3", "status": "held",
         "depends_on": ["DAILY-U3-C1", "U3-GEN-C1"],
         "waiting_on": {"who": "hadi", "since": SINCE,
                        "delivered": ["DAILY-U3-C1"]}}]
def state(jobs):
    r = {"jobs": jobs, "focus": {"unit": "U3"}}
    pv = focus.preview_state(r, None, NOW)
    f = D.r_dailies({"reg": r, "dailies": {"items": [{"t": NOW - 238*60}]},
                     "now": NOW, "render": None})
    return pv["state"], (f[0]["severity"] if f else "none")

plants = []
def plant(name, fn):
    jobs = copy.deepcopy(base()); fn(jobs); plants.append((name, state(jobs)))

plant("open PREVIEW-U4-C1 running, no marker", lambda j: j.append({"id": "PREVIEW-U4-C1", "status": "running"}))
plant("open U4-DRAFT-C1 running, no render_kind", lambda j: j.append({"id": "U4-DRAFT-C1", "status": "running"}))
plant("open U4-C1 running render_kind Draft (capital)", lambda j: j.append({"id": "U4-C1", "status": "running", "render_kind": "Draft"}))
plant("open DRAFTU4C1 running", lambda j: j.append({"id": "DRAFTU4C1", "status": "running"}))
plant("open U4-FINAL-C1 running render_kind final", lambda j: j.append({"id": "U4-FINAL-C1", "status": "running", "render_kind": "final"}))
plant("delivered preview_delivery 'true' string", lambda j: j[0].update(preview_delivery="true"))
plant("dep superseded not done", lambda j: j[1].update(status="superseded"))
plant("held undelivered DAILY with marker", lambda j: j.append({"id": "DAILY-U4-C1", "status": "held", "preview_delivery": True, "hold": "x"*20}))
plant("scheduled DRAFT seed with hold field", lambda j: j.append({"id": "DRAFT-U4-C1", "status": "scheduled", "hold": "waiting on inputs, long reason"}))
plant("second carrier good after malformed first", lambda j: j.insert(0, {"id": "LOCK-U2", "status": "held", "depends_on": ["DAILY-U3-C1"], "waiting_on": "hadi"}))
plant("delivered ancient done preview (other unit)", lambda j: (j.append({"id": "DAILY-U1-C1", "status": "done", "preview_delivery": True}), j[3]["waiting_on"].update(delivered=["DAILY-U1-C1"])))
for name, s in plants:
    print(f"PLANT {name}: preview_state={s[0]} dailies_severity={s[1]}")
