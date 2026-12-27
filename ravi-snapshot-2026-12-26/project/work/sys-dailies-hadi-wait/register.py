import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
W = "work/sys-dailies-hadi-wait"
review = {
  "id": "REV-SYS-DAILIES-HADI-WAIT", "type": "review", "kind": "system",
  "unit": ["all"], "request": "H199", "status": "scheduled", "est_min": 6,
  "depends_on": ["SYS-DAILIES-HADI-WAIT"],
  "reviews": ["SYS-DAILIES-HADI-WAIT"],
  "skills": ["~/workspace/custom-skills/worker_review/SKILL.md",
             "~/workspace/custom-skills/worker_build/SKILL.md",
             "~/workspace/custom-skills/worker_ops/SKILL.md"],
  "created": now,
  "task": "Review SYS-DAILIES-HADI-WAIT against its task, claim_proof and evidence in work/sys-dailies-hadi-wait/. Judge the real product: DAILIES reports waiting-on-Hadi as a note only on structured evidence (well-formed waiting_on, lock dependencies all done, delivered ids done delivery jobs, no live preview/daily or open render job), and an undelivered changed stretch still fires the binding order. Verdict right way or shortcut, must-fix/archive split; record spelling_shape_evidence on close. Read-only; no Blender/film/pins/delivery, do not resend any film.",
  "claim_proof": {
    "scope": "single",
    "boundary": "drift DAILIES rule, focus.preview_state/hadi_wait_state and constraint-panel diagnosis only; out of scope: film, delivery, lock decision, other drift rules",
    "reference": "probe 12 passed 0 failed; live DAILIES severity note naming LOCK-U3 waiting since 2026-12-26T07:33-05:00",
    "known_bad": "probe-before 10 passed 2 failed: delivered-and-waiting shape earned the resend order before the fix",
    "live_shape": "live jobs.json: waiting_on carriers 1 (LOCK-U3), live preview jobs 0, open constraint seeds 0, dailies.json newest 07:33 EST Dec 26"},
}
def f(d):
    for j in d["jobs"]:
        if j["id"] == "SYS-DAILIES-HADI-WAIT":
            j["status"] = "code-done"
            j["code_done"] = {
              "derived": [
                {"claim": "probe 12 passed, 0 failed",
                 "source": f"{W}/probe.py cases",
                 "basis": "known-bad probe against live code",
                 "cwd": "OPS",
                 "command": f"python3 ~/workspace/projects/section-zero-blender/{W}/probe.py",
                 "log": f"~/workspace/projects/section-zero-blender/{W}/probe.log"},
                {"claim": "probe-before 10 passed, 2 failed",
                 "source": "same probe before the fix",
                 "basis": "known-bad before the fix",
                 "cwd": "OPS",
                 "command": f"python3 ~/workspace/projects/section-zero-blender/{W}/probe.py",
                 "log": f"~/workspace/projects/section-zero-blender/{W}/probe-before.log"},
                {"claim": "test 73/73 PASS",
                 "source": "OPS test_auditor_dailies_rule.py",
                 "basis": "waiting_hadi cells through drift r_dailies and constraint panel",
                 "cwd": "OPS",
                 "command": "python3 test_auditor_dailies_rule.py",
                 "log": f"~/workspace/projects/section-zero-blender/{W}/test.log"},
                {"claim": "source jobs 1434, judged 1, named unjudged 1433, live preview jobs 0, open constraint seeds 0",
                 "source": "live jobs.json census",
                 "basis": "every job in the register",
                 "cwd": "OPS",
                 "command": f"python3 ~/workspace/projects/section-zero-blender/{W}/census.py",
                 "log": f"~/workspace/projects/section-zero-blender/{W}/census.log"}],
              "hostile": [
                {"shape": "ready undelivered daily beside the wait",
                 "result": "refused by name: waiting evidence rejected, DAILIES severity drift with DO NOW order"},
                {"shape": "open draft/RENDER/DAILY seed beside the wait",
                 "result": "refused by name: waiting evidence rejected, DAILIES severity drift with DO NOW order"},
                {"shape": "prose/empty/future waiting_on, delivered not a delivery job or superseded",
                 "result": "refused by name: waiting evidence rejected, DAILIES severity drift with DO NOW order"},
                {"shape": "lock dependency unfinished/missing, depends_on malformed, waiting job not held",
                 "result": "refused by name: waiting evidence rejected, DAILIES severity drift with DO NOW order"},
                {"shape": "unhashable job id in register",
                 "result": "refused by name: unnameable job excluded from byid, no crash, fail-closed"}]}
            j["prose_count_evidence"] = {"files": [{
                "path": f"{W}/README.md", "cwd": "PROJ",
                "logs": [f"{W}/probe-before.log", f"{W}/probe.log",
                         f"{W}/probe-rerun.log", f"{W}/test.log",
                         f"{W}/test-drift.log", f"{W}/test-trigger.log",
                         f"{W}/test-roles-fix.log", f"{W}/census.log",
                         f"{W}/diff.log"],
                "exempt": [
                  {"token": "1-3", "reason": "unit range from task text, not a derived count"},
                  {"token": "07:33", "reason": "delivery time from task text"},
                  {"token": "26", "reason": "date"},
                  {"token": "08:36", "reason": "auditor time from task text"},
                  {"token": "63", "reason": "auditor age from task text"},
                  {"token": "note/sev1", "reason": "severity label, not a count"}]}]}
            j["census_evidence"] = {"censuses": [{
                "source": "every job in live jobs.json (waiting_on carriers, live preview jobs and open constraint seeds judged, rest named unjudged)",
                "source_count": 1434, "judged_count": 1,
                "named_unjudged_count": 1433,
                "unjudged_reasons": ["jobs that are not a waiting_on carrier, live preview job or open constraint seed cannot change the DAILIES waiting evidence"],
                "command": f"python3 ~/workspace/projects/section-zero-blender/{W}/census.py",
                "cwd": "OPS",
                "log": f"~/workspace/projects/section-zero-blender/{W}/census.log"}]}
    if not any(j["id"] == review["id"] for j in d["jobs"]):
        d["jobs"].append(review)
jobsdb.update(f)
print("ok", now)
