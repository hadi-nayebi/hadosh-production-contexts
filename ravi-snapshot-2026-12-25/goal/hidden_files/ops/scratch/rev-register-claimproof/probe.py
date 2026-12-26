"""Reviewer probes for SYS-REGISTER-CLAIMPROOF-AT-ENTRY. Temp registers only."""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb, focus

GOOD = {"scope": "single", "boundary": "probe target only; out of scope: everything else",
        "reference": "probe reference case named", "known_bad": "probe known bad case named",
        "live_shape": "probe live shape of the register"}
BAD = {"scope": "single", "boundary": "only this thing"}

def job(jid, **kw):
    j = {"id": jid, "type": "build", "kind": "system", "status": "scheduled",
         "unit": "U3", "est_min": 5, "claim_proof": copy.deepcopy(GOOD)}
    j.update(kw); return j

def attempt(seed_jobs, mutate):
    fd, p = tempfile.mkstemp(suffix=".json"); os.close(fd)
    json.dump({"requests": [], "jobs": seed_jobs}, open(p, "w"))
    before = open(p, "rb").read()
    try:
        jobsdb.update(mutate, path=p)
        return "ok", open(p, "rb").read() != before
    except BaseException as e:
        return f"{type(e).__name__}: {e}", open(p, "rb").read() == before
    finally:
        os.unlink(p)
        if os.path.exists(p + ".lock"): os.unlink(p + ".lock")

def add(j): return lambda d: d["jobs"].append(j)
def setf(jid, **kw):
    def fn(d):
        for j in d["jobs"]:
            if j["id"] == jid: j.update(kw)
    return fn
def delf(jid, *keys):
    def fn(d):
        for j in d["jobs"]:
            if j["id"] == jid:
                for k in keys: j.pop(k, None)
    return fn

n = 0
def show(label, r):
    global n; n += 1
    print(f"{n:02d} {label}: {r[0][:170]} | file_unchanged_or_changed={r[1]}")

# A: every entry status, new job, incomplete proof
for st in jobsdb.ENTRY_STATUSES:
    kw = {"status": st, "claim_proof": copy.deepcopy(BAD)}
    if st == "held": kw["hold"] = "probe"
    if st == "running": kw["worker"] = "w1"
    show(f"A new {st} incomplete", attempt([], add(job("P-A", **kw))))
# A2: legacy spellings normalised into entry statuses
show("A2 new 'applied' incomplete", attempt([], add(job("P-A2", status="applied", claim_proof=copy.deepcopy(BAD)))))
show("A3 new 'held: reason' incomplete", attempt([], add(job("P-A3", status="held: later", claim_proof=copy.deepcopy(BAD)))))

# B: grandfathered held incomplete transitions
legacy = job("P-LEG", status="held", hold="legacy", claim_proof=copy.deepcopy(BAD))
for st in jobsdb.ENTRY_STATUSES:
    if st == "held": continue
    kw = {"status": st}
    if st == "running": kw["worker"] = "w1"
    show(f"B legacy held->{st}", attempt([copy.deepcopy(legacy)], setf("P-LEG", **kw)))
show("B legacy held->done", attempt([copy.deepcopy(legacy)], setf("P-LEG", status="done")))
show("B legacy held note edit", attempt([copy.deepcopy(legacy)], setf("P-LEG", note="x")))
show("B legacy held proof edit still incomplete", attempt([copy.deepcopy(legacy)],
     setf("P-LEG", claim_proof={"scope": "single", "boundary": "other only"})))
show("B legacy held->applied", attempt([copy.deepcopy(legacy)], setf("P-LEG", status="applied")))

# C: weakening variants on complete scheduled
base = job("P-C")
show("C delete claim_proof", attempt([copy.deepcopy(base)], delf("P-C", "claim_proof")))
show("C shorten known_bad", attempt([copy.deepcopy(base)],
     lambda d: d["jobs"][0]["claim_proof"].update(known_bad="bad")))
show("C weaken + status change to held", attempt([copy.deepcopy(base)],
     lambda d: (d["jobs"][0].update(status="held", hold="h"),
                d["jobs"][0]["claim_proof"].update(boundary="only this"))))
show("C scope single->class no enumeration", attempt([copy.deepcopy(base)],
     lambda d: d["jobs"][0]["claim_proof"].update(scope="class")))

# D: reclassification escapes (same edit)
show("D system build -> video review + strip proof", attempt([copy.deepcopy(base)],
     setf("P-C", kind="video", type="review", claim_proof=None)))
show("D system build -> video build single boundary-only", attempt([copy.deepcopy(base)],
     setf("P-C", kind="video", claim_proof={"scope": "single",
          "boundary": "one instance only; out of scope: the rest"})))
vb = job("P-VB", kind="video")
show("D video build -> video research + strip proof", attempt([vb],
     setf("P-VB", type="research", claim_proof=None)))

# E: worker rules
run_legacy = job("P-RUN", status="running")  # complete proof, no worker (pre-gate shape)
show("E grandfathered running no worker, note edit", attempt([copy.deepcopy(run_legacy)], setf("P-RUN", note="x")))
show("E running->code-done no worker", attempt([copy.deepcopy(run_legacy)], setf("P-RUN", status="code-done")))
cd = job("P-CD", status="code-done")
show("E code-done->running no worker", attempt([cd], setf("P-CD", status="running")))
run_ok = job("P-RUN2", status="running", worker="w1")
show("E worker swap non-empty", attempt([run_ok], setf("P-RUN2", worker="w2")))
show("E running worker deleted", attempt([copy.deepcopy(run_ok)], delf("P-RUN2", "worker")))

# F/G: delete+re-add, rename
def replace(newj):
    def fn(d):
        d["jobs"] = [j for j in d["jobs"] if j["id"] != "P-C"] + [newj]
    return fn
show("F delete complete, re-add same id incomplete same status",
     attempt([copy.deepcopy(base)], replace(job("P-C", claim_proof=copy.deepcopy(BAD)))))
show("G delete complete, add incomplete new id",
     attempt([copy.deepcopy(base)], replace(job("P-NEW", claim_proof=copy.deepcopy(BAD)))))

# H: no-kind/no-request shapes
for label, kw in [
    ("type ops only", {"type": "ops"}),
    ("type absent id SYS-X", {"type": None, "id": "SYS-X"}),
    ("type absent id U3-X unit U3", {"type": None, "id": "U3-X"}),
    ("type research id FOO-1 unit U3", {"type": "research", "id": "FOO-1"}),
    ("type build+review kind absent", {"type": "build+review", "id": "FOO-2"}),
]:
    j = job(kw.pop("id", "P-H"), claim_proof=None, **kw)
    j.pop("kind", None)
    if j.get("type") is None: j.pop("type")
    show(f"H no-kind/no-request {label}", attempt([], add(j)))

# I: malformed entries
j = job("P-I", claim_proof=copy.deepcopy(BAD)); del j["id"]
show("I new scheduled incomplete, no id", attempt([], add(j)))
j = job("P-I2", claim_proof=["not", "a", "dict"])
show("I claim_proof is a list", attempt([], add(j)))
j = job("P-I3", claim_proof=dict(GOOD, scope=["single"]))
show("I scope is a list", attempt([], add(j)))

# K: add_json merge paths on temp register
def attempt_addjson(seed, obj):
    fd, p = tempfile.mkstemp(suffix=".json"); os.close(fd)
    json.dump({"requests": [], "jobs": seed}, open(p, "w"))
    before = open(p, "rb").read()
    try:
        jobsdb.add_json(obj, path=p); return "ok", open(p, "rb").read() != before
    except BaseException as e:
        return f"{type(e).__name__}: {e}", open(p, "rb").read() == before
    finally:
        os.unlink(p)
        if os.path.exists(p + ".lock"): os.unlink(p + ".lock")
show("K add_json merge legacy held->scheduled incomplete",
     attempt_addjson([copy.deepcopy(legacy)], {"id": "P-LEG", "status": "scheduled"}))
show("K add_json merge weaken complete scheduled",
     attempt_addjson([copy.deepcopy(base)], {"id": "P-C", "claim_proof": copy.deepcopy(BAD)}))
show("K add_json new held incomplete",
     attempt_addjson([], job("P-K", status="held", hold="h", claim_proof=None)))

# J: live register invariant (read-only)
live = json.load(open(os.path.join(OPS, "jobs.json")))
from collections import Counter
inv = Counter(); legacy_n = 0
for j in live["jobs"]:
    bad = focus.claim_proof_problems(j, live, register=True)
    if j["status"] in ("scheduled", "running", "code-done") and bad:
        inv[(j["status"], "incomplete")] += 1
        print("   live incomplete", j["status"], j["id"], bad)
    if j["status"] in ("held", "waiting_blender_admission") and bad:
        legacy_n += 1
    if j["status"] == "running" and not (isinstance(j.get("worker"), str) and j["worker"].strip()):
        inv[("running", "no worker")] += 1
        print("   live running no worker", j["id"])
print(f"J live: {len(live['jobs'])} jobs; scheduled/running/code-done incomplete or running-no-worker: {dict(inv)}; "
      f"held/waiting incomplete (grandfathered): {legacy_n}")
