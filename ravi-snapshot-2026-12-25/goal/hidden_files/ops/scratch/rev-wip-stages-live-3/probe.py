import sys, os
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import focus, drift_check, dashboard
focus.STAGE_LIMITS_APPROVED = True
res = []
def check(name, cond, ev=""):
    res.append((name, bool(cond), str(ev)[:220]))

def reg(n_rev, extra=(), requests=()):
    return {"focus": {"allowed_units": ["U2"]}, "requests": list(requests), "jobs":
            [{"id": f"c{i}", "unit": "U2", "status": "code-done", "type": "build"} for i in range(n_rev)] +
            [{"id": f"B-READY{i}", "unit": "U2", "status": "scheduled", "type": "build", "kind": "video"}
             for i in range(3)] + list(extra)}

# drift MIN3/MIX at 3 and 4: no build launch; at 2 builds ordered
for n in (3, 4):
    f = drift_check.r_wip({"reg": reg(n)}) + drift_check.r_mix({"reg": reg(n), "throughput": {}, "process_review": {}})
    check(f"drift n={n} no build launch order",
          not any("launch the ready" in x["order"] or "register and launch" in x["order"] for x in f),
          [x["order"][:60] for x in f])
f2 = drift_check.r_wip({"reg": reg(2)})
check("drift n=2 build order stands", any("launch the ready in-focus" in x["order"] for x in f2))

# dashboard jobs_diag: request debt + ready builds at n=3
r = reg(3, requests=[{"id": "H999", "text": "probe ask", "from": "hadi"}])
jd = dashboard.jobs_diag(r, [])
check("jobs_diag debt at 3: schedule, no launch-or-schedule",
      any("schedule them; reviews launch" in d["change"] for d in jd)
      and not any("launch or schedule" in d["change"] for d in jd), [d["change"][:70] for d in jd])
check("jobs_diag at 3: no build worker launch order",
      not any("launch a build worker" in d["change"] for d in jd), [d["change"][:70] for d in jd])

# dashboard diagnose: ledger DEBT + question block (research worker) at n=3
dashboard.load_jobs = lambda: reg(3)
plan = {"blocks": [{"id": "Q1", "title": "q", "status": "waiting", "question": "why?",
                    "type": "build", "units": ["U2"], "after": []}]}
try:
    dg = dashboard.diagnose(plan, [], [{}], 0, ledger=[{"status": "DEBT", "n": 1, "ask": "probe ask"}])
    check("diagnose ledger DEBT at 3: register+schedule, no launch worker",
          any("register and schedule" in d["change"] for d in dg)
          and not any("launch a worker for" in d["change"] for d in dg), [d["change"][:70] for d in dg])
    check("diagnose research-worker order at 3 (ungated path?)",
          not any("give it a research worker" in d["change"] for d in dg),
          [d["change"][:70] for d in dg if "research" in d["change"]])
except Exception as e:
    check("diagnose runs", False, repr(e))

for name, ok, ev in res:
    print(("PASS " if ok else "FAIL ") + name + (" | " + ev if ev else ""))
print(f"{sum(ok for _, ok, _ in res)}/{len(res)}")
