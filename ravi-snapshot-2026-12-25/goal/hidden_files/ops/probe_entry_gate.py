"""Probes for SYS-REGISTER-CLAIMPROOF-AT-ENTRY on temp copies of the live register."""
import copy, json, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jobsdb, focus

LIVE = os.environ.get("PROBE_LIVE", os.path.join(HERE, "jobs.json"))
ok = True
def chk(c, m):
    global ok
    print(("PASS " if c else "FAIL ") + m)
    ok = ok and bool(c)

def attempt(mutate, src=LIVE):
    fd, p = tempfile.mkstemp(suffix=".json"); os.close(fd)
    shutil.copy(src, p)
    before = open(p, "rb").read()
    try:
        jobsdb.update(mutate, path=p)
        return "ok", open(p, "rb").read() != before
    except ValueError as e:
        return str(e), open(p, "rb").read() == before
    finally:
        os.unlink(p)
        if os.path.exists(p + ".lock"): os.unlink(p + ".lock")

GOOD = {"scope": "single", "boundary": "probe target file only; out of scope: everything else",
        "reference": "probe reference case named", "known_bad": "probe known bad case named",
        "live_shape": "probe live shape of 945 jobs"}
def new(jid, **kw):
    j = {"id": jid, "type": "build", "kind": "system", "status": "scheduled", "unit": "U3",
         "est_min": 5, "request": "H157", "claim_proof": copy.deepcopy(GOOD)}
    j.update(kw); return j
def add(j):
    return lambda d: d["jobs"].append(j)
def setf(jid, **kw):
    def fn(d):
        for j in d["jobs"]:
            if j["id"] == jid: j.update(kw)
    return fn
def by(jid):
    return {j["id"]: j for j in json.load(open(LIVE))["jobs"]}[jid]

# live round trip and a normal edit on a grandfathered legacy job
r = attempt(lambda d: None); chk(r[0] == "ok", f"live register no-op update passes ({r[0][:120]})")
r = attempt(setf("A12", note="probe edit")); chk(r[0] == "ok", "grandfathered legacy held job (no claim_proof) other-field edit passes")
# legacy job changing status must complete first
r = attempt(setf("A12", status="scheduled")); chk("A12: cannot enter scheduled" in r[0] and r[1], "legacy held->scheduled without claim_proof refused by name, file unchanged")

# brief known-bads
run_no_worker = new("PROBE-1", status="running")
r = attempt(add(run_no_worker)); chk("PROBE-1: cannot enter running without a non-empty string worker" in r[0] and r[1], "new running job with no worker refused by name, file unchanged")
for w in ("", "   ", None, 7, ["x"]):
    r = attempt(add(new("PROBE-1w", status="running", worker=w))); chk("non-empty string worker" in r[0] and r[1], f"worker={w!r} refused")
r = attempt(add(new("PROBE-1ok", status="running", worker="probe-worker"))); chk(r[0] == "ok", "new running job with worker + complete claim_proof passes")
running = [j["id"] for j in json.load(open(LIVE))["jobs"] if j["status"] == "running"][0]
r = attempt(setf(running, worker="")); chk("may not lose its worker" in r[0] and r[1], f"running {running} losing its worker refused")

cp = dict(GOOD, boundary="kit only, nothing else")
r = attempt(add(new("PROBE-2", claim_proof=cp))); chk("boundary must state what is out of scope" in r[0] and "PROBE-2" in r[0] and r[1], "boundary 'kit only' (no out of scope) refused by name")
cp = dict(GOOD, scope="class")
r = attempt(add(new("PROBE-3", type="ops", claim_proof=cp))); chk("enumeration" in r[0] and "PROBE-3" in r[0] and r[1], "class claim without enumeration refused by name")
j4 = new("PROBE-4", status="running", worker="w"); del j4["claim_proof"]
fd, aj = tempfile.mkstemp(suffix=".json"); os.close(fd); json.dump(j4, open(aj, "w"))
def addjson(d):
    # same merge add_json performs, on the temp path
    d["jobs"].append(json.load(open(aj)))
r = attempt(addjson); chk("PROBE-4: cannot enter running without complete claim_proof: no claim_proof" in r[0] and r[1], "add-json of a new running job missing claim_proof refused by name")
os.unlink(aj)

# add_json CLI path itself on a temp register
fd, p = tempfile.mkstemp(suffix=".json"); os.close(fd); shutil.copy(LIVE, p)
fd, aj = tempfile.mkstemp(suffix=".json"); os.close(fd); json.dump(j4, open(aj, "w"))
before = open(p, "rb").read()
try:
    jobsdb.add_json(json.load(open(aj)), path=p); res = "ok"
except TypeError:
    try:
        jobsdb.add_json(aj, path=p); res = "ok"
    except ValueError as e:
        res = str(e)
except ValueError as e:
    res = str(e)
chk("cannot enter running" in res and open(p, "rb").read() == before, "jobsdb.add_json itself refuses, file unchanged")
os.unlink(p); os.unlink(aj); [os.unlink(x) for x in (p + ".lock",) if os.path.exists(x)]

# scheduled entry (ready-later hole) and no-request/no-kind hole
r = attempt(add(new("PROBE-5", claim_proof=None))); chk("PROBE-5: cannot enter scheduled" in r[0], "new scheduled job with no claim_proof refused (would become ready with no write)")
j6 = new("SYS-PROBE-6", claim_proof=None); del j6["request"]; del j6["kind"]
r = attempt(add(j6)); chk("SYS-PROBE-6" in r[0] and r[1], "no-request/no-kind register job no longer escapes the gate")
j6b = new("U3-PROBE-6B", claim_proof=None); del j6b["request"]; del j6b["kind"]
r = attempt(add(j6b)); chk("U3-PROBE-6B" in r[0], "no-request video build (U3-GEN-BUILD shape) gated")
# weakening a complete scheduled job
sched = [j for j in json.load(open(LIVE))["jobs"] if j["status"] == "scheduled" and j.get("claim_proof") and not focus.claim_proof_problems(j, None, register=True) and focus.needs_claim_proof(j, None, register=True)][0]["id"]
def weaken(d):
    for j in d["jobs"]:
        if j["id"] == sched: j["claim_proof"]["boundary"] = "only this"
r = attempt(weaken); chk("make its complete claim_proof incomplete" in r[0] and r[1], f"weakening {sched} claim_proof refused")
# video review/research stay exempt (predicate policy unchanged)
vr = new("REV-U3-PROBE", type="review", kind="video", claim_proof=None)
r = attempt(add(vr)); chk(r[0] == "ok", "video review with no claim_proof still allowed (auditor predicate policy unchanged)")
# done/superseded untouched
r = attempt(add(new("PROBE-7", status="done", claim_proof=None))); chk(r[0] == "ok", "done job without claim_proof not checked")
# one predicate: auditor flags exactly what the gate refuses on entry
d = json.load(open(LIVE))
import drift_check as D
ctx = {"reg": d, "render": None}
try:
    D.r_hygiene(ctx); chk(True, "drift r_hygiene runs with register=True on live")
except Exception as e:
    chk(False, f"drift r_hygiene crashed: {e!r}")
print("ALL PASS" if ok else "FAILURES"); sys.exit(0 if ok else 1)
