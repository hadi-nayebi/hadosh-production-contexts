"""Reviewer plants for SYS-STARTED-KIND-AT-LAUNCH. Run from OPS."""
import copy, json, os, sys, tempfile
sys.path.insert(0, os.getcwd())
import jobsdb

P = F = 0
def ck(name, cond, extra=""):
    global P, F
    if cond: P += 1; print("PASS", name)
    else: F += 1; print("FAIL", name, extra)

TS = "2026-12-26T04:00:00-05:00"
def job(st, **kw):
    j = {"id": "PLANT-1", "status": st}
    j.update(kw); return j
def probs(before, after):
    return jobsdb.started_kind_problems(before, {"jobs": after})

# every non-gated status -> each gated status, unstamped: refuse
for prev in ("scheduled", "held", "waiting_blender_admission", "superseded"):
    for st in ("running", "code-done", "done"):
        ck(f"{prev}->{st} unstamped refused", bool(probs([job(prev)], [job(st)])))
# gated->gated unstamped (legacy) transitions refuse
for prev, st in (("running","code-done"),("code-done","done"),("running","done"),("done","running")):
    ck(f"legacy {prev}->{st} unstamped refused", bool(probs([job(prev)], [job(st)])))
# stamped admit from each prev
for prev in ("scheduled","held","waiting_blender_admission","superseded","running"):
    ck(f"{prev}->running stamped admitted",
       not probs([job(prev)], [job("running", started_at=TS, kind="video")]))
# new id directly gated
ck("new running unstamped refused", bool(probs([], [job("running")])))
ck("new done stamped admitted", not probs([], [job("done", started_at=TS, kind="system")]))
ck("new scheduled unstamped admitted", not probs([], [job("scheduled")]))
# partial stamps refuse naming only missing
r = probs([job("scheduled")], [job("running", started_at=TS)])
ck("started only refused, kind named", bool(r) and "no kind" in r[0], r)
r = probs([job("scheduled")], [job("running", kind="video")])
ck("kind only refused, started named", bool(r) and "no started_at" in r[0], r)
# spelling precedence: legacy `started` valid admits; garbage started_at shadows it
ck("legacy started spelling admitted",
   not probs([job("scheduled")], [job("running", started=TS, kind="video")]))
ck("garbage started_at shadows valid started refused",
   bool(probs([job("scheduled")], [job("running", started_at="junk", started=TS, kind="video")])))
ck("empty started_at falls to started admitted",
   not probs([job("scheduled")], [job("running", started_at="", started=TS, kind="video")]))
# hostile started_at shapes refuse, no crash
for v in (True, 0, -5, float("nan"), float("inf"), 10**400, [TS], {"t": TS},
          "1990-01-01T00:00:00-05:00", "2999-01-01T00:00:00-05:00", "next tuesday"):
    try:
        r = probs([job("scheduled")], [job("running", started_at=v, kind="video")])
        ck(f"started_at {type(v).__name__} {str(v)[:20]} refused", bool(r))
    except Exception as e:
        ck(f"started_at {type(v).__name__} no crash", False, repr(e))
# hostile kind shapes: gate refuses; validate refuses present garbage
for v in ("banana", "Video", " video", ["video"], {"k":1}, True, None, 1):
    r = probs([job("scheduled")], [job("running", started_at=TS, kind=v)])
    ck(f"kind {v!r} gate refused", bool(r))
    try:
        jobsdb.validate({"requests": [], "jobs": [job("scheduled", kind=v)]})
        ck(f"kind {v!r} validate refused", False)
    except ValueError:
        ck(f"kind {v!r} validate refused", True)
# weakening same-status
base = job("running", started_at=TS, kind="video")
ck("delete kind same status refused", bool(probs([base], [job("running", started_at=TS)])))
ck("delete started same status refused", bool(probs([base], [job("running", kind="video")])))
ck("corrupt started same status refused",
   bool(probs([base], [job("running", started_at="junk", kind="video")])))
ck("unrelated edit stamped admitted",
   not probs([base], [dict(base, notes="x")]))
# legacy unstamped same-status unrelated edit admitted (history)
ck("legacy done notes edit admitted",
   not probs([job("done")], [job("done", notes="verdict copy")]))
ck("legacy done -> superseded admitted",
   not probs([job("done")], [job("superseded")]))
# value rewrite (not loss): admitted by design -- recorded for triage
ck("started_at rewrite to other valid admitted (design)",
   not probs([base], [job("running", started_at="2026-12-26T01:00:00-05:00", kind="video")]))
ck("kind flip video->system admitted (design)",
   not probs([base], [job("running", started_at=TS, kind="system")]))

# end-to-end update() on temp register: refusal writes nothing
with tempfile.TemporaryDirectory() as td:
    path = os.path.join(td, "jobs.json")
    seed = {"requests": [], "jobs": [job("scheduled", type="ops", est_min=5,
            worker="plant-worker",
            claim_proof={"scope": "single",
                         "boundary": "in scope: plant job; out of scope: film",
                         "reference": "plant reference case",
                         "known_bad": "plant known-bad case",
                         "live_shape": "plant live shape"})]}
    json.dump(seed, open(path, "w"))
    try:
        jobsdb.update(lambda d: d["jobs"][0].update(status="running"), path)
        ck("update unstamped running refused", False)
    except ValueError as e:
        ck("update unstamped running refused", "started/kind gate" in str(e), e)
    ck("refused update wrote nothing",
       json.load(open(path))["jobs"][0]["status"] == "scheduled")
    jobsdb.update(lambda d: d["jobs"][0].update(
        status="running", started_at=TS, kind="system"), path)
    ck("update stamped running admitted",
       json.load(open(path))["jobs"][0]["status"] == "running")

# live census: running/code-done all stamped now; check issues only history
reg = jobsdb.read()
iss = jobsdb.started_kind_issues(reg)
ck("live running/code-done fully stamped",
   not iss.get("running") and not iss.get("code-done"), iss.keys())
print(f"\n{P} PASS, {F} FAIL")
sys.exit(1 if F else 0)
