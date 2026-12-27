"""JOBSDB-REREVIEW (Dec 25 2026, REV-U2-STRIP section 2): a later review (by finished
time) supersedes an earlier review's COPIED verdict; hand edits and legacy verdicts
(no verdict_copy record) are never overwritten, but a covered job that disagrees with
its latest covering review is flagged and the write refused; a "mixed: ..." summary
buckets as mixed, never as shortcut.
Usage: python3 test_verdict_rereview.py [path/to/jobsdb.py]   (default: the live module)
Known-bad: run against scratch/jobsdb-rereview/jobsdb-old.py -> must FAIL
(probe: unit2-build/scratch/revstrip/probe_rereview.py)."""
import importlib.machinery, importlib.util, json, os, sys, tempfile

mod = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "jobsdb.py")
_ld = importlib.machinery.SourceFileLoader("jobsdb_t", mod)
J = importlib.util.module_from_spec(importlib.util.spec_from_loader("jobsdb_t", _ld))
_ld.exec_module(J)

fails = 0
def chk(ok, name, extra=""):
    global fails
    print(("PASS " if ok else "FAIL ") + name + (f"  {extra}" if extra and not ok else ""))
    fails += 0 if ok else 1

def reg(jobs):
    p = os.path.join(tempfile.mkdtemp(), "jobs.json")
    json.dump({"requests": [], "jobs": jobs}, open(p, "w"))
    return p
def by(p):
    return {j["id"]: j for j in json.load(open(p))["jobs"]}
def noop(d): return d
def try_update(p, fn=noop):
    def stamped(d):
        # started/kind gate (SYS-STARTED-KIND-AT-LAUNCH): stamp only jobs
        # this edit moves into a gated status
        before = {j.get("id"): j.get("status") for j in d["jobs"]}
        out = fn(d)
        d = out if out is not None else d
        for j in d["jobs"]:
            if j.get("status") in ("running", "code-done", "done") \
                    and before.get(j.get("id")) != j.get("status"):
                j.setdefault("started_at", "2000-01-01T00:00:00Z")  # before fixture finishes
                j.setdefault("kind", "video")
        return d
    try:
        J.update(stamped, path=p); return True
    except ValueError:
        return False
def refused(p, fn=noop):
    try:
        J.update(fn, path=p)
        return False
    except ValueError:
        return True

T1, T2 = "2026-12-25T02:00:00-05:00", "2026-12-25T02:30:00-05:00"

# 1. Probe flow, per-job: R1 shortcut copied, redo, R2 right way -> B ends right way.
p = reg([{"id": "B", "type": "build", "status": "code-done"},
         {"id": "R1", "type": "review", "status": "done", "reviews": ["B"],
          "method_verdict": "shortcut", "finished": T1}])
J.update(noop, path=p)
chk(by(p)["B"]["method_verdict"] == "shortcut", "R1 verdict copied")
try_update(p, lambda d: d["jobs"].append(
    {"id": "R2", "type": "review", "status": "done", "reviews": ["B"],
     "review_verdicts": {"B": "right way"}, "finished": T2}) or d)
b = by(p)["B"]
chk(b["method_verdict"] == "right way" and b["reviewed_by"] == "R2"
    and b["verdict_copy"] == {"by": "R2", "value": "right way"},
    "later re-review supersedes earlier copied verdict (per-job)", b)

# 2. Probe flow, single verdict on R2.
p = reg([{"id": "B", "type": "build", "status": "code-done"},
         {"id": "R1", "type": "review", "status": "done", "reviews": ["B"],
          "method_verdict": "shortcut", "finished": T1},
         {"id": "R2", "type": "review", "status": "done", "reviews": ["B"],
          "method_verdict": "right way", "finished": T2}])
try_update(p)
chk(by(p)["B"]["method_verdict"] == "right way" and by(p)["B"]["reviewed_by"] == "R2",
    "later re-review supersedes earlier copied verdict (single)", by(p)["B"])

# 3. Probe exactly as written: no timestamps at all, register order decides.
d = {"jobs": [{"id": "B", "type": "build"},
              {"id": "R1", "type": "review", "reviews": ["B"], "method_verdict": "shortcut"}]}
J._copy_review_verdicts(d)
d["jobs"].append({"id": "R2", "type": "review", "reviews": ["B"], "review_verdicts": {"B": "right way"}})
J._copy_review_verdicts(d)
chk(d["jobs"][0]["method_verdict"] == "right way" and J.review_verdict_problems(d) == [],
    "timeless re-review supersedes (probe_rereview.py)", d["jobs"][0])

# 4. Finished time beats register order: R2 (later finish) listed before R1.
p = reg([{"id": "B", "type": "build", "status": "code-done", "method_verdict": "shortcut",
          "reviewed_by": "R1", "verdict_copy": {"by": "R1", "value": "shortcut"}},
         {"id": "R2", "type": "review", "status": "done", "reviews": ["B"],
          "review_verdicts": {"B": "right way"}, "finished": T2},
         {"id": "R1", "type": "review", "status": "done", "reviews": ["B"],
          "method_verdict": "shortcut", "finished": T1}])
try_update(p)
chk(by(p)["B"]["method_verdict"] == "right way" and by(p)["B"]["reviewed_by"] == "R2",
    "order is by review finished time, not register position", by(p)["B"])

# 5. An older review revising its verdict cannot overwrite a later review's copy.
p = reg([{"id": "B", "type": "build", "status": "code-done", "method_verdict": "right way",
          "reviewed_by": "R2", "verdict_copy": {"by": "R2", "value": "right way"}},
         {"id": "R1", "type": "review", "status": "done", "reviews": ["B"],
          "method_verdict": "shortcut (revised text)", "finished": T1},
         {"id": "R2", "type": "review", "status": "done", "reviews": ["B"],
          "review_verdicts": {"B": "right way"}, "finished": T2}])
try_update(p)
chk(by(p)["B"]["method_verdict"] == "right way" and by(p)["B"]["reviewed_by"] == "R2",
    "older review never overwrites a later review's copy", by(p)["B"])

# 6. Hand edit after a copy: never overwritten, and disagreement with the latest
#    covering review is flagged (write refused) instead of silent.
p = reg([{"id": "B", "type": "build", "status": "code-done"},
         {"id": "R1", "type": "review", "status": "done", "reviews": ["B"],
          "method_verdict": "shortcut", "finished": T1}])
J.update(noop, path=p)
def hand_then_r2(d):
    for j in d["jobs"]:
        if j["id"] == "B":
            j["method_verdict"] = "right way (hand correction)"
    d["jobs"].append({"id": "R2", "type": "review", "status": "done", "reviews": ["B"],
                      "review_verdicts": {"B": "shortcut"}, "finished": T2})
    return d
chk(refused(p, hand_then_r2), "hand edit disagreeing with latest review: write refused")
chk(by(p)["B"]["method_verdict"] == "shortcut", "refused write left the register unchanged")

# 6b. Hand edit that agrees in bucket with the latest review: text preserved, no flag.
p = reg([{"id": "B", "type": "build", "status": "code-done", "method_verdict": "right way (hand note)",
          "reviewed_by": "R1", "verdict_copy": {"by": "R1", "value": "shortcut"}},
         {"id": "R1", "type": "review", "status": "done", "reviews": ["B"],
          "method_verdict": "shortcut", "finished": T1},
         {"id": "R2", "type": "review", "status": "done", "reviews": ["B"],
          "review_verdicts": {"B": "right way"}, "finished": T2}])
ok = try_update(p)
chk(ok and by(p)["B"]["method_verdict"] == "right way (hand note)",
    "hand edit agreeing with latest review: write allowed, text never overwritten", by(p)["B"])

# 7. Legacy verdict (no verdict_copy): protected, but disagreement is flagged.
p = reg([{"id": "A", "type": "build", "status": "code-done", "method_verdict": "shortcut",
          "reviewed_by": "R-OLD"},
         {"id": "R", "type": "review", "status": "done", "reviews": ["A"],
          "review_verdicts": {"A": "right way"}, "finished": T2}])
chk(refused(p), "legacy verdict disagreeing with latest review: write refused, not silent")
chk(by(p)["A"]["method_verdict"] == "shortcut" and by(p)["A"]["reviewed_by"] == "R-OLD",
    "legacy verdict itself never overwritten")

# 8. "mixed: 1 right way, 3 shortcut" buckets as mixed: allowed, never copied.
chk(J._bucket("mixed: 1 right way, 3 shortcut") == "mixed"
    and J._bucket("mixed (per job)") == "mixed"
    and J._bucket("shortcut (superseded)") == "shortcut"
    and J._bucket("right way") == "right",
    "_bucket tests the mixed prefix before shortcut/right words")
p = reg([{"id": "A", "type": "build", "status": "code-done"},
         {"id": "B", "type": "build", "status": "code-done"},
         {"id": "R", "type": "review", "status": "done", "reviews": ["A", "B"],
          "method_verdict": "mixed: 1 right way, 1 shortcut",
          "review_verdicts": {"A": "right way", "B": "shortcut"}, "finished": T2}])
ok = not refused(p)
b = by(p)
chk(ok and b["A"]["method_verdict"] == "right way" and b["B"]["method_verdict"] == "shortcut",
    "mixed summary with counts allowed; per-job verdicts copied", {k: b[k].get("method_verdict") for k in "AB"})

# 9. The live REV-ROLES-FIX shape: R2 single right way over jobs R1 left shortcut
#    (superseded) -> flagged; resolved by explicit per-job verdicts on R2.
p = reg([{"id": "X", "type": "build", "status": "superseded", "method_verdict": "shortcut", "reviewed_by": "R1"},
         {"id": "Y", "type": "build", "status": "superseded", "method_verdict": "shortcut", "reviewed_by": "R1"},
         {"id": "Z", "type": "build", "status": "done", "method_verdict": "right way", "reviewed_by": "R2"},
         {"id": "R1", "type": "review", "status": "done", "reviews": ["X", "Y"],
          "method_verdict": "shortcut", "started_at": T1},
         {"id": "R2", "type": "review", "status": "done", "reviews": ["X", "Y", "Z"],
          "method_verdict": "right way", "started_at": T2}])
probs = J.review_verdict_problems(json.load(open(p)))
chk(len(probs) == 2 and all(pr.startswith(("X:", "Y:")) for pr in probs),
    "single right-way review over superseded shortcut jobs is reported (REV-ROLES-FIX case)", probs)
chk(refused(p), "unresolved mismatch refuses the write")
def resolve(d):
    for j in d["jobs"]:
        if j["id"] == "R2":
            j["method_verdict"] = "mixed: 1 right way, 2 shortcut (superseded)"
            j["review_verdicts"] = {"X": "shortcut (superseded)", "Y": "shortcut (superseded)",
                                    "Z": "right way"}
            j["finished_at"] = T2   # verdict write carries its timestamp
    return d
try_update(p, resolve)
b = by(p)
chk(b["X"]["method_verdict"] == "shortcut" and b["Y"]["method_verdict"] == "shortcut"
    and b["Z"]["method_verdict"] == "right way"
    and J.review_verdict_problems(json.load(open(p))) == [],
    "per-job verdicts on the later review resolve it; history verdicts unchanged",
    {k: b[k].get("method_verdict") for k in "XYZ"})

# 10. A later review that gives no verdict for the job leaves the verdict standing.
p = reg([{"id": "B", "type": "build", "status": "code-done"},
         {"id": "R1", "type": "review", "status": "done", "reviews": ["B"],
          "method_verdict": "shortcut", "finished": T1},
         {"id": "R2", "type": "review", "status": "scheduled", "reviews": ["B"]}])
try_update(p)
chk(by(p)["B"]["method_verdict"] == "shortcut", "verdict-less later review disturbs nothing")

# 11. Same review revising its own verdict still follows through (regression).
p = reg([{"id": "A", "type": "build", "status": "code-done"},
         {"id": "R", "type": "review", "status": "running", "reviews": ["A"],
          "review_verdicts": {"A": "right way"}, "finished": T1}])
J.update(noop, path=p)
try_update(p, lambda d: [j.__setitem__("review_verdicts", {"A": "shortcut"}) for j in d["jobs"] if j["id"] == "R"] and d)
chk(by(p)["A"]["method_verdict"] == "shortcut", "a review revising its own verdict updates its copy")

print("ALL PASS" if not fails else f"FAILED {fails}")
sys.exit(1 if fails else 0)
