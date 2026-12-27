"""OPS-RULES-0155 (Dec 25 2026): est_min single field, review verdict copy,
Workers/WIP rule (Hadi's yes 01:55: min 3 when >=3 independent in-focus jobs,
WIP cap 6, constraint-feeding first, never out-of-focus to reach three)."""
import os, sys, json, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
fails = []
def chk(c, msg):
    print(("PASS " if c else "FAIL ") + msg)
    if not c: fails.append(msg)

import jobsdb
tmp = tempfile.mkdtemp()
p = os.path.join(tmp, "jobs.json")
base = {"requests": [{"id": "H1"}], "jobs": [
    {"id": "B1", "type": "build", "status": "code-done", "estimate_min": 10},
    {"id": "B2", "type": "build", "status": "code-done", "est_min": 7, "estimate_min": 99},
    {"id": "B3", "type": "build", "status": "code-done", "method_verdict": "right way", "reviewed_by": "R-OLD"},
    {"id": "R1", "type": "review", "status": "running", "est_min": 8, "reviews": ["B1", "B3"],
     # started/kind gate (SYS-STARTED-KIND-AT-LAUNCH)
     "started_at": "2026-12-25T01:50:00-05:00", "kind": "video"},
]}
json.dump(base, open(p, "w"))
d = jobsdb.update(lambda d: None, path=p)
by = {j["id"]: j for j in d["jobs"]}
chk(by["B1"].get("est_min") == 10 and "estimate_min" not in by["B1"], "estimate_min migrates to est_min on write")
chk(by["B2"]["est_min"] == 7 and "estimate_min" not in by["B2"], "existing est_min wins; legacy key dropped")
try:
    jobsdb.validate({"requests": [], "jobs": [{"id": "X", "status": "done", "estimate_min": 3}]})
    chk(False, "validate rejects estimate_min")
except ValueError:
    chk(True, "validate rejects estimate_min")
def verdict(d):
    for j in d["jobs"]:
        if j["id"] == "R1": j["method_verdict"] = "right way (R1)"; j["status"] = "done"; j["finished_at"] = "2026-12-25T02:00:00-05:00"
d = jobsdb.update(verdict, path=p)
by = {j["id"]: j for j in d["jobs"]}
chk(by["B1"].get("method_verdict") == "right way (R1)" and by["B1"].get("reviewed_by") == "R1",
    "review verdict copied onto the reviewed job in the same write")
chk(by["B3"]["method_verdict"] == "right way" and by["B3"]["reviewed_by"] == "R-OLD",
    "a verdict from a different review is never overwritten")
def str_reviews(d):
    d["jobs"].append({"id": "B4", "type": "build", "status": "code-done",
                      # started/kind gate (SYS-STARTED-KIND-AT-LAUNCH)
                      "started_at": "2026-12-25T01:55:00-05:00", "kind": "video",
                      "code_done": {"derived": [], "derived_none": "fixture, no numbers",
                                    "hostile": [], "hostile_na": "fixture, no check"},
                      "claim_proof": {"scope": "single", "boundary": "fixture B4 only; out of scope: everything else",
                                      "reference": "fixture B4 reference", "known_bad": "fixture B4 known bad", "live_shape": "fixture B4 live shape"}})  # entry gate (SYS-REGISTER-CLAIMPROOF-AT-ENTRY)
    d["jobs"].append({"id": "R2", "type": "review", "status": "done", "reviews": "B4", "method_verdict": "shortcut",
                      # started/kind gate (SYS-STARTED-KIND-AT-LAUNCH)
                      "started_at": "2026-12-25T02:00:00-05:00", "kind": "video",
                      "finished_at": "2026-12-25T02:05:00-05:00"})
d = jobsdb.update(str_reviews, path=p)
by = {j["id"]: j for j in d["jobs"]}
chk(by["B4"].get("method_verdict") == "shortcut", "reviews given as a string also copies")
shutil.rmtree(tmp)

import focus as F, constraint_panel as CP
chk(F.WIP_CAP == 6 and CP.WIP_CAP == 6, "WIP cap is 6, one source (focus.py) used by constraint_panel")
J = lambda i, **k: dict({"id": i, "status": "scheduled", "unit": "U1"}, **k)
three = [J("U1-A"), J("U1-B"), J("U1-C")]
launch, mn = F.launch_plan(three, 1, 0)
chk(mn and len(launch) == 2, "3 independent in-focus jobs, 1 worker: minimum applies, launch 2")
launch, mn = F.launch_plan(three[:1], 1, 0)
chk(not mn and len(launch) == 1, "1 ready job: minimum does not apply, still launched as free capacity")
launch, mn = F.launch_plan(three, 3, 3)
chk(launch == [], "3 workers running: nothing ordered")
launch, mn = F.launch_plan(three, 0, 6)
chk(launch == [], "6 in-focus jobs running (cap): nothing ordered even under 3 workers")
launch, _ = F.launch_plan(three, 2, 0, feeding={"U1-C"})
chk([j["id"] for j in launch] == ["U1-C"], "constraint-feeding job goes first")
jobs = [dict(id="RENDER-S1", status="running", depends_on=["U1-B"]),
        dict(id="U1-B", status="done", depends_on=["U1-A"]), dict(id="U1-A", status="done")]
chk(F.feeds_constraint(jobs) == {"U1-B", "U1-A"}, "feeds_constraint follows the render's dependency chain")
reg = {"focus": {"unit": "U1"}, "requests": [], "jobs": [
    J("U5-X", unit="U5"), dict(id="GRID-BENCH", status="scheduled", task="Run origin-grid bench"),
    dict(id="U3-Y", status="held", hold="Units 3-6 wait", unit="U3")]}
ready = F.ready_first(reg["jobs"], F.focus_units(reg))
launch, _ = F.launch_plan(ready, 0, 0)
chk(launch == [], "never out-of-focus or held work to reach three")

import dashboard as D
reg2 = {"focus": {"unit": "U1"}, "requests": [], "jobs": [
    J("U1-A"), J("U1-B"), J("U1-C"), J("U1-D"), J("U5-X", unit="U5"),
    dict(id="RENDER-S1", status="scheduled", unit="U1", depends_on=["U1-D"])]}
orders = " ".join(x["change"] for x in D.jobs_diag(reg2, [dict(status="running", name="w1")]))
chk("U1-D" in orders and orders.count("DO NOW: Ravi launch") == 2 and "U5-X" not in orders,
    "jobs_diag: 2 launches (to reach 3), render-feeding U1-D first, no out-of-focus")
# SYS-VOCAB-CLOSE (Dec 25 2026, rescope of REV-SYS-CI-GREEN-U3-3): the
# register vocabulary is closed at the write edge. Every live type/role
# value is accepted; every near-miss spelling is refused by name (job id +
# field + value), so test_drift's fixed enumeration covers every value
# jobs.json can hold. Absent type stays valid (history/fixtures; a
# typeless gate id classifies neither); a present type/admission_role
# must be exact -- no case, space, separator or list variants.
def _vocab_reg(**job):
    j = {"id": "VOCAB-X", "status": "scheduled"}
    j.update(job)
    return {"requests": [], "jobs": [j]}
for _t in jobsdb.TYPES:
    try:
        jobsdb.validate(_vocab_reg(type=_t)); _ok = True
    except ValueError:
        _ok = False
    chk(_ok, f"vocab: live type {_t!r} accepted")
for _r in jobsdb.ADMISSION_ROLES:
    try:
        jobsdb.validate(_vocab_reg(type="build", admission_role=_r)); _ok = True
    except ValueError:
        _ok = False
    chk(_ok, f"vocab: live admission_role {_r!r} accepted")
try:
    jobsdb.validate(_vocab_reg()); _ok = True
except ValueError:
    _ok = False
chk(_ok, "vocab: absent type and absent admission_role accepted")
for _t in ("draft", "test", "banana", "preview", "BUILD", "Build", " build",
           "build ", "build+review", "research + build", "research/build",
           "", None, 7, True, ["build"], ["ops", "banana"], {"t": "build"}):
    try:
        jobsdb.validate(_vocab_reg(type=_t)); _msg = ""
    except ValueError as _e:
        _msg = str(_e)
    chk("VOCAB-X" in _msg and "type" in _msg and repr(_t) in _msg,
        f"vocab: type {_t!r} refused by name ({_msg!r})")
for _r in ("film-gate", "film_gate_maybe", "film", "FILM_GATE", " film_gate ",
           "Film_Gate", "render ", "Render", "render-later", "prerender",
           "banana", "", None, 3, True, ["render"]):
    try:
        jobsdb.validate(_vocab_reg(type="build", admission_role=_r)); _msg = ""
    except ValueError as _e:
        _msg = str(_e)
    chk("VOCAB-X" in _msg and "admission_role" in _msg and repr(_r) in _msg,
        f"vocab: admission_role {_r!r} refused by name ({_msg!r})")
# live shape: the real register conforms (every job validates).
import copy as _copy
_live = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "jobs.json")))
try:
    jobsdb.validate(_copy.deepcopy(_live)); _ok = True
except ValueError as _e:
    _ok = False; print("live register refused:", _e)
chk(_ok, f"vocab: live register ({len(_live['jobs'])} jobs) validates")
print("ALL PASS" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
