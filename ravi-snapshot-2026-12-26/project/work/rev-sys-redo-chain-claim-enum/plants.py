"""Reviewer hostile probes for SYS-REDO-CHAIN-CLAIM-ENUM.
Scratch registers only (tempfile, real copies); live jobs.json untouched.
"""
import copy, json, os, sys, tempfile
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb, redo_chain

CP = {"scope": "single",
      "boundary": "reviewer fixture only; out of scope: everything else",
      "reference": "fixture reference", "known_bad": "fixture known bad",
      "live_shape": "fixture live shape"}
fails = []

def chk(cond, name, extra=""):
    print(("PASS " if cond else "FAIL ") + name, extra)
    if not cond:
        fails.append(name)

def chain(base, n, typ):
    ids = [base] + [f"{base}-{i}" for i in range(2, n + 1)]
    return [{"id": jid, "type": typ, "status": "superseded",
             "method_verdict": "shortcut", "est_min": 5} for jid in ids]

def attempt(jobs, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as fh:
        json.dump({"requests": [], "jobs": copy.deepcopy(jobs)}, fh)
    before = open(path).read()
    try:
        jobsdb.update(mutate, path=path)
        return True, "", open(path).read() != before
    except ValueError as e:
        return False, str(e), open(path).read() != before
    finally:
        os.unlink(path)
        if os.path.exists(path + ".lock"):
            os.unlink(path + ".lock")

def add(job):
    def fn(d):
        d["jobs"].append(copy.deepcopy(job))
    return fn

nxt_br = {"id": "REV-X-4", "type": "build+review", "status": "scheduled",
          "est_min": 5, "claim_proof": dict(CP)}

# 1. build+review REV- exempt cell: vocab refusal, NOT cap; drift no cap
jobs = chain("REV-X", 3, "build+review")
ok, msg, changed = attempt(jobs, add(nxt_br))
chk(not ok and "not in" in msg and "redo chain cap" not in msg
    and not changed,
    "build+review REV- registration refused by vocabulary, not cap", msg[:160])
chk(redo_chain.capped_chains(jobs + [nxt_br]) == {},
    "drift predicate does not cap build+review REV- chain")

# 2. launch of pre-registered (history-shape) build+review REV-: vocab
jobs2 = jobs + [dict(nxt_br)]
def launch(d):
    for j in d["jobs"]:
        if j["id"] == "REV-X-4":
            j["status"] = "running"; j["worker"] = "fixture"
            j["started_at"] = "2026-12-26T07:05:00-05:00"
            j["kind"] = "system"
ok, msg, changed = attempt(jobs2, launch)
chk(not ok and "not in" in msg and "redo chain cap" not in msg
    and not changed,
    "build+review REV- launch refused by vocabulary, not cap", msg[:160])

# 3. build+review in capped bare chain: cap refusal by name, unchanged
jobs3 = chain("X", 3, "build")
ok, msg, changed = attempt(jobs3, add(
    {"id": "X-4", "type": "build+review", "status": "scheduled",
     "est_min": 5, "claim_proof": dict(CP)}))
chk(not ok and "redo chain cap" in msg and not changed,
    "build+review capped cell refused by cap by name", msg[:160])
chk(bool(redo_chain.capped_chains(jobs3)),
    "drift predicate caps bare X chain")

# 4. positive control: under-cap build registers (fixture duty satisfied)
jobs4 = chain("Y", 2, "build")
ok, msg, changed = attempt(jobs4, add(
    {"id": "Y-3", "type": "build", "status": "scheduled",
     "est_min": 5, "claim_proof": dict(CP)}))
chk(ok and changed, "under-cap build registration allowed", msg[:160])

# 5. build+review naming own base loses REV- exemption: cap refuses
jobs5 = chain("REV-Z", 3, "build+review")
for j in jobs5:
    j["reviews"] = ["REV-Z"]
ok, msg, changed = attempt(jobs5, add(
    {"id": "REV-Z-4", "type": "build+review", "status": "scheduled",
     "est_min": 5, "claim_proof": dict(CP), "reviews": ["REV-Z"]}))
chk(not ok and "redo chain cap" in msg and not changed,
    "build+review REV- own-base reviews: cap refuses", msg[:160])

print("ALL PASS" if not fails else f"FAILURES {fails}")
sys.exit(1 if fails else 0)
