#!/usr/bin/env python3
"""Reviewer hostile plants beyond builder catalogue. Temp registers only.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/rev-sys-codedone-review-entry/plants.py
"""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="live code-done shapes Dec 25 21:39",
          known_bad="code-done with no review naming it accepted",
          live_shape="live jobs.json code-done x reviews shapes")
START = "2026-12-26T03:00:00-05:00"; FINISH = "2026-12-26T04:00:00-05:00"
def job(**kw):
    j = dict(id="PROBE-1", type="build", status="running", worker="probe",
             kind="system", started_at=START, est_min=5,
             claim_proof=copy.deepcopy(CP),
             code_done=dict(derived=[], derived_none="probe", hostile=[], hostile_na="probe"),
             hold="probe hold")
    j.update(kw); return j
def review(**kw):
    j = job(id="REV-PROBE-1", type="review", status="scheduled", reviews=["PROBE-1"])
    j.update(kw); return j
def attempt(prev, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": prev}).encode()); os.close(fd)
    try:
        jobsdb.update(lambda d: mutate(d) and None, path=path); return True, ""
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"
    finally:
        os.unlink(path)
fails = []
def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {msg}"))
    if not cond: fails.append(name)
def refused_named(msg): return "PROBE-1" in msg

# 1 normalize 'applied' -> code-done must not evade
ok, m = attempt([job()], lambda d: d["jobs"][0].update(status="applied"))
chk("applied->code-done uncovered refused by name", not ok and refused_named(m), m)
# 2 type spellings: list / case / padded must refuse somewhere by name, never silent accept
for t in (["build"], "Build", "build ", " build", "build+ops", "research+build+ops"):
    ok, m = attempt([job(type=t)], lambda d: d["jobs"][0].update(status="code-done"))
    chk(f"type {t!r} entering code-done uncovered refused", not ok, m or "accepted")
# 3 review type spellings do not cover
for t in (["review"], "Review", "review ", "review+ops"):
    ok, m = attempt([job(), review(type=t)], lambda d: d["jobs"][0].update(status="code-done"))
    chk(f"review type {t!r} does not cover", not ok and refused_named(m), m or "accepted")
# 4 duplicate entries in reviews list: canonical? observe accept (exact strings naming it)
ok, m = attempt([job(), review(reviews=["PROBE-1", "PROBE-1"])],
                lambda d: d["jobs"][0].update(status="code-done"))
chk("duplicate reviews entries still cover (exact strings)", ok, m)
# 5 review status waiting_blender_admission does not cover, near miss named
ok, m = attempt([job(), review(status="waiting_blender_admission")],
                lambda d: d["jobs"][0].update(status="code-done"))
chk("waiting_blender review refused + near miss named",
    not ok and "waiting_blender_admission" in m, m)
# 6 review finishes done+verdict in same edit while target code-done: verdict copy covers
prev = [job(status="code-done"), review(status="running")]
def finish(d):
    d["jobs"][1].update(status="done", method_verdict="right way", finished_at=FINISH)
ok, m = attempt(prev, finish)
chk("review done+verdict same edit passes (verdict lands)", ok, m)
# 7 weakening: review held, verdict only on review not target -> refuse
prev = [job(status="code-done"), review()]
ok, m = attempt(prev, lambda d: d["jobs"][1].update(status="held", method_verdict="right way"))
chk("hold review (verdict on review only) refused", not ok and refused_named(m), m or "accepted")
# 8 rename target id while code-done covered -> new id uncovered? observe
prev = [job(status="code-done"), review()]
ok, m = attempt(prev, lambda d: d["jobs"][0].update(id="PROBE-2"))
chk("rename code-done target id refused (new uncovered id / deletion)",
    not ok, m or "accepted")
# 9 method_verdict 'unsure' recorded: task says recorded verdict covers; observe + flag
ok, m = attempt([job(method_verdict="unsure")], lambda d: d["jobs"][0].update(status="code-done"))
print(f"OBSERVE method_verdict='unsure' entering code-done: ok={ok} {m[:120]}")
# 10 garbage verdict string covers per literal task (truth out of boundary): observe
ok, m = attempt([job(method_verdict="banana")], lambda d: d["jobs"][0].update(status="code-done"))
print(f"OBSERVE method_verdict='banana': ok={ok} {m[:120]}")
# 11 add_json uncovered new code-done refused; same-batch review passes
fd, path = tempfile.mkstemp(suffix=".json")
os.write(fd, json.dumps({"requests": [], "jobs": []}).encode()); os.close(fd)
try:
    try:
        jobsdb.add_json({"jobs": [job(status="code-done")]}, path=path)
        chk("add_json uncovered code-done refused", False, "accepted")
    except Exception as e:
        chk("add_json uncovered code-done refused", "PROBE-1" in str(e), str(e))
    try:
        jobsdb.add_json({"jobs": [job(status="code-done"), review()]}, path=path)
        chk("add_json same-batch review passes", True)
    except Exception as e:
        chk("add_json same-batch review passes", False, str(e))
finally:
    os.unlink(path)
# 12 padded status spelling
ok, m = attempt([job()], lambda d: d["jobs"][0].update(status=" code-done"))
chk("padded status refused somewhere by name", not ok, m or "accepted")
# 13 legacy uncovered code-done: check issues names it, unrelated edit passes
legacy = {"requests": [], "jobs": [job(status="code-done")]}
issues = jobsdb.code_done_review_issues(copy.deepcopy(legacy))
chk("legacy uncovered named by issues", len(issues) == 1 and "PROBE-1" in issues[0], str(issues))
ok, m = attempt([job(status="code-done")], lambda d: d["jobs"][0].update(note="touched"))
chk("legacy uncovered unrelated edit passes (history-safe)", ok, m)
# 14 covered code-done, review reviews list gains malformed entry -> weakening refuse
prev = [job(status="code-done"), review()]
ok, m = attempt(prev, lambda d: d["jobs"][1].update(reviews=["PROBE-1", 42]))
chk("malform covering list refused", not ok and refused_named(m), m or "accepted")
# 15 self-cover: build job listing itself in reviews, type build
ok, m = attempt([job(reviews=["PROBE-1"])], lambda d: d["jobs"][0].update(status="code-done"))
chk("self-listing build does not cover", not ok and refused_named(m), m or "accepted")
# 16 two reviews, one malformed one canonical -> canonical covers
prev = [job(), review(id="REV-BAD", reviews="PROBE-1"), review()]
ok, m = attempt(prev, lambda d: d["jobs"][0].update(status="code-done"))
chk("canonical review covers beside malformed one", ok, m)

print("FAILURES:", fails if fails else "none")
sys.exit(1 if fails else 0)
