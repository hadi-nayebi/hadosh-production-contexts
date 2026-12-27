"""OPS-MIX-DECLARED-SHORT probe: r_mix video-lane order vs declaration.

Scenarios A-G through the real drift_check.r_mix on fixture registers.
Prints one line per scenario: severity + order head. Run on old code
(before.log: A orders busywork) and new code (probe.log: A is a note,
every other scenario unchanged)."""
import copy, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D

SK = os.path.expanduser("~/workspace/custom-skills/worker_ops/SKILL.md")
CP = {"scope": "single", "boundary": "fixture only; out of scope: all else",
      "reference": "fixture reference case", "known_bad": "fixture known bad case",
      "live_shape": "fixture live shape case"}


def job(i, **kw):
    j = {"id": i, "type": "build", "status": "running", "worker": "abc",
         "est_min": 10, "skills": [SK], "started_at": "2026-12-26T13:00:00-05:00",
         "unit": "U3", "claim_proof": dict(CP)}
    j.update(kw)
    return j


DECL = {"lane": "video", "since": "2026-12-26T13:30:39-05:00",
        "until": {"waiting_on_job": "LOCK-U3"},
        "reason": "no real video job exists; marginal audits are busywork"}


def base(decl="valid", n_sys=2, ready_video=False, blk=False):
    jobs = [job("U3-V1", kind="video")]
    jobs += [job(f"OPS-S{k}", kind="system", type="ops", unit=["all"])
             for k in range(n_sys)]
    jobs.append(job("DAILY-U3-C6", kind="video", status="done",
                    preview_delivery=True))
    jobs.append(job("LOCK-U3", kind="video", type="ops", status="held",
                    depends_on=["DAILY-U3-C6"],
                    waiting_on={"who": "hadi",
                                "since": "2026-12-26T07:33:00-05:00",
                                "delivered": ["DAILY-U3-C6"]}))
    if decl is not None:
        d = copy.deepcopy(DECL) if decl == "valid" else decl
        jobs.append(job("OPS-LANE-NO-BUSYWORK-1330", kind="system",
                        type="ops", unit=["all"], status="done",
                        lane_short_declared=d))
    if ready_video:
        jobs.append(job("U3-V9", kind="video", status="scheduled"))
    if blk:
        jobs.append(job("U3-Q", kind="video",
                        status="waiting_blender_admission"))
    return {"focus": {"unit": "U3", "allowed_units": ["U3", "U4"]},
            "jobs": jobs}


def mix(reg, subject):
    got = [f for f in D.r_mix({"reg": reg, "process_review": {}})
           if f.get("subject") == subject]
    if not got:
        return "none"
    f = got[0]
    return f"{f['severity']}: {f['order'][:60]}"


print("A declared+held+none-ready video:", mix(base(), "video"))
print("B no declaration video:          ", mix(base(decl=None), "video"))
print("C declared+ready video:          ", mix(base(ready_video=True), "video"))
for label, decl in [
        ("prose", "no busywork"),
        ("lane-system", {**DECL, "lane": "system"}),
        ("until-ghost", {**DECL, "until": {"waiting_on_job": "LOCK-U9"}}),
        ("since-future", {**DECL, "since": "2027-01-01T00:00:00-05:00"}),
        ("reason-short", {**DECL, "reason": "none"}),
        ("extra-key", {**DECL, "forever": True})]:
    print(f"D malformed {label:14s} video:", mix(base(decl=decl), "video"))
reg = base()
for j in reg["jobs"]:
    if j["id"] == "OPS-LANE-NO-BUSYWORK-1330":
        j["status"] = "running"
print("D declaration not done video:    ", mix(reg, "video"))
reg = base()
for j in reg["jobs"]:
    if j["id"] == "LOCK-U3":
        j["waiting_on"] = "hadi"
print("D prose waiting_on video:        ", mix(reg, "video"))
reg = base(n_sys=1)
reg["jobs"].append(job("OPS-R0", kind="system", type="ops", unit=["all"],
                       status="scheduled"))
print("E declared+ready system system:  ", mix(reg, "system"))
print("G declared+slot-blocked video:   ", mix(base(blk=True), "video"))
import focus
for label, reg in [("none", None), ("list", []), ("jobs-str", {"jobs": "x"}),
                   ("job-list", {"jobs": [42]}),
                   ("decl-list", {"jobs": [{"id": "X", "status": "done",
                                            "lane_short_declared": []}]})]:
    fn = getattr(focus, "lane_short_declared_state", None)
    print(f"F hostile {label:10s} state:",
          "no function (old code)" if fn is None else fn(reg))
