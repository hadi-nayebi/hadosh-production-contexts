"""SYS-DAILIES-HADI-WAIT probe: DAILIES must report 'waiting on Hadi,
nothing new' (note, no order) when the focus unit is delivered and
held only on Hadi's watch, and must still fire its binding order when
a changed stretch is undelivered. Run from OPS dir:
python3 ~/workspace/projects/section-zero-blender/work/sys-dailies-hadi-wait/probe.py
"""
import copy
import sys

sys.path.insert(0, ".")
import drift_check as D
import focus

NOW = D.parse_t("2026-12-26T11:31:00-05:00")
SINCE = "2026-12-26T07:33:00-05:00"
ok = []


def check(name, cond, detail=""):
    ok.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + (f"  {detail}" if detail and not cond else ""))


def base_jobs():
    return [
        {"id": "DAILY-U3-C1", "status": "done", "preview_delivery": True},
        {"id": "U3-GEN-C1", "status": "done"},
        {"id": "LOCK-U3", "status": "held",
         "depends_on": ["DAILY-U3-C1", "U3-GEN-C1"],
         "waiting_on": {"who": "hadi", "since": SINCE,
                        "delivered": ["DAILY-U3-C1"]}},
        {"id": "U4-AUDIT", "status": "running", "kind": "video"},
    ]


def reg(jobs):
    return {"jobs": jobs, "focus": {"unit": "U3", "allowed_units": ["U3", "U4"]}}


def dailies(jobs, age_min=238):
    return D.r_dailies({"reg": reg(jobs),
                        "dailies": {"items": [{"t": NOW - age_min * 60}]},
                        "now": NOW, "render": None})


def mutated(fn):
    jobs = copy.deepcopy(base_jobs())
    fn(jobs)
    return jobs


# Reference (live shape): delivered, held only on Hadi, nothing open.
f = dailies(base_jobs())
check("reference waiting-on-Hadi: note, no DO NOW order",
      len(f) == 1 and f[0]["severity"] == "note"
      and "waiting on Hadi" in f[0]["evidence"]
      and f[0]["order"].startswith("No action required"), str(f))
pv = focus.preview_state(reg(base_jobs()), None, NOW)
check("reference preview_state waiting_hadi names LOCK-U3",
      pv["state"] == "waiting_hadi" and pv["job"] == "LOCK-U3", str(pv))

# Known-bad: undelivered changed chunk (ready daily) still fires.
jobs = mutated(lambda j: j.append(
    {"id": "DAILY-U3-C7", "status": "scheduled", "preview_delivery": True,
     "depends_on": [], "type": "build", "kind": "video",
     "claim_proof": {"scope": "single", "boundary": "x out of scope",
                     "reference": "r", "known_bad": "k", "live_shape": "l"}}))
f = dailies(jobs)
check("known-bad ready undelivered daily: binding order fires",
      len(f) == 1 and f[0]["severity"] == "drift"
      and f[0]["order"].startswith("DO NOW"), str(f))

# Known-bad: open draft render (changed frames in production, no daily
# registered yet) still fires.
jobs = mutated(lambda j: j.append(
    {"id": "DRAFT-U3-C7", "status": "running", "render_kind": "draft"}))
f = dailies(jobs)
check("known-bad open draft render: binding order fires",
      len(f) == 1 and f[0]["severity"] == "drift"
      and f[0]["order"].startswith("DO NOW"), str(f))

# Malformed / prose waiting_on never silences.
for name, w in [("prose", "hadi"),
                ("empty delivered", {"who": "hadi", "since": SINCE,
                                     "delivered": []}),
                ("future since", {"who": "hadi",
                                  "since": "2026-12-27T07:33:00-05:00",
                                  "delivered": ["DAILY-U3-C1"]}),
                ("delivered not a delivery job",
                 {"who": "hadi", "since": SINCE, "delivered": ["U3-GEN-C1"]}),
                ("delivered missing job",
                 {"who": "hadi", "since": SINCE, "delivered": ["DAILY-NOPE"]})]:
    jobs = mutated(lambda j, w=w: j[2].update(waiting_on=w))
    f = dailies(jobs)
    check(f"waiting_on {name}: binding order fires",
          len(f) == 1 and f[0]["severity"] == "drift", str(f))

# Lock dependencies not all done: work still producing, fires.
jobs = mutated(lambda j: j[1].update(status="scheduled"))
f = dailies(jobs)
check("lock dependency unfinished: binding order fires",
      len(f) == 1 and f[0]["severity"] == "drift", str(f))

# No waiting job at all: unchanged absent order.
jobs = mutated(lambda j: j[2].pop("waiting_on"))
f = dailies(jobs)
check("no waiting_on: binding order fires",
      len(f) == 1 and f[0]["severity"] == "drift"
      and "no live preview" in f[0]["evidence"], str(f))

# Fresh daily: silent regardless.
check("fresh daily: no finding", dailies(base_jobs(), age_min=30) == [])

print(f"\n{sum(ok)} passed, {len(ok) - sum(ok)} failed")
sys.exit(0 if all(ok) else 1)
