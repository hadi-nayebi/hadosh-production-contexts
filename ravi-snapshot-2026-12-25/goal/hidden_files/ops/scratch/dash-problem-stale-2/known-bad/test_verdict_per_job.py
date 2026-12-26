"""JOBSDB-VERDICT-PER-JOB (Dec 25 2026): per-job review verdicts, copy once, refuse a
single verdict on a mixed review, never overwrite another review or a hand edit.
Usage: python3 test_verdict_per_job.py [path/to/jobsdb.py]   (default: the live module)
Known-bad: run against jobsdb.pre-verdictperjob-20261225.py.bak -> must FAIL."""
import importlib.util, json, os, sys, tempfile

mod = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "jobsdb.py")
import importlib.machinery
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

# 1. The REV-U2-FADES case: mixed review, single verdict copied, then a job corrected by hand.
p = reg([{"id": "KIT", "type": "build", "status": "code-done"},
         {"id": "EXP", "type": "build", "status": "code-done"},
         {"id": "LEAD", "type": "build", "status": "code-done"},
         {"id": "REV", "type": "review", "status": "done", "reviews": ["KIT", "EXP", "LEAD"],
          "method_verdict": "right way"}])
J.update(noop, path=p)
def hand_fix(d):
    for j in d["jobs"]:
        if j["id"] in ("KIT", "EXP"):
            j["method_verdict"] = "shortcut"
        if j["id"] == "REV":            # reviewer moves to per-job verdicts, drops the single one
            j["review_verdicts"] = {"KIT": "shortcut", "EXP": "shortcut", "LEAD": "right way"}
            j.pop("method_verdict", None)
    return d
J.update(hand_fix, path=p)
for _ in range(3):
    J.update(noop, path=p)
b = by(p)
chk(b["KIT"]["method_verdict"] == "shortcut" and b["EXP"]["method_verdict"] == "shortcut"
    and b["LEAD"]["method_verdict"] == "right way",
    "hand-corrected shortcut verdicts survive later writes (REV-U2-FADES overwrite bug)",
    {k: b[k].get("method_verdict") for k in ("KIT", "EXP", "LEAD")})

# 2. Hand edit WITHOUT the reviewer switching to per-job: single 'right way' stays on REV -> must be refused.
p = reg([{"id": "A", "type": "build", "status": "code-done"},
         {"id": "B", "type": "build", "status": "code-done"},
         {"id": "R", "type": "review", "status": "done", "reviews": ["A", "B"], "method_verdict": "right way"}])
J.update(noop, path=p)
def edit_only(d):
    for j in d["jobs"]:
        if j["id"] == "A":
            j["method_verdict"] = "shortcut"
    return d
refused = False
try:
    J.update(edit_only, path=p)
except ValueError:
    refused = True
b = by(p)
chk(refused or b["A"]["method_verdict"] == "shortcut",
    "single verdict on a now-mixed review: refused (never silently reverts the hand edit)",
    b["A"].get("method_verdict"))
chk(refused, "single verdict on a now-mixed review is REFUSED with an error")

# 3. Single verdict + mixed review_verdicts -> refused.
p = reg([{"id": "A", "type": "build", "status": "code-done"}, {"id": "B", "type": "build", "status": "code-done"}])
refused = False
try:
    J.update(lambda d: d["jobs"].append({"id": "R", "type": "review", "status": "done", "reviews": ["A", "B"],
                                         "method_verdict": "right way",
                                         "review_verdicts": {"A": "right way", "B": "shortcut"}}) or d, path=p)
except ValueError:
    refused = True
chk(refused, "single method_verdict alongside mixed review_verdicts is refused")

# 4. Per-job verdicts copied, each to its own job.
p = reg([{"id": "A", "type": "build", "status": "code-done"}, {"id": "B", "type": "build", "status": "code-done"},
         {"id": "R", "type": "review", "status": "done", "reviews": ["A", "B"],
          "review_verdicts": {"A": "right way", "B": "shortcut (flat handles)"}}])
J.update(noop, path=p); b = by(p)
chk(b["A"].get("method_verdict") == "right way" and b["B"].get("method_verdict") == "shortcut (flat handles)"
    and b["A"].get("reviewed_by") == "R" and b["B"].get("reviewed_by") == "R",
    "review_verdicts copied per job with reviewed_by", {k: b[k].get("method_verdict") for k in "AB"})

# 5. A different review's verdict is never overwritten (per-job or single). Since
#    JOBSDB-REREVIEW the disagreement is also flagged: the write is refused until
#    the latest review records a per-job verdict or the verdict is aligned.
p = reg([{"id": "A", "type": "build", "status": "code-done", "method_verdict": "shortcut", "reviewed_by": "R-OLD"},
         {"id": "R", "type": "review", "status": "done", "reviews": ["A"], "review_verdicts": {"A": "right way"}}])
refused = False
try:
    J.update(noop, path=p)
except ValueError:
    refused = True
b = by(p)
chk(refused and b["A"]["method_verdict"] == "shortcut" and b["A"]["reviewed_by"] == "R-OLD",
    "another review's verdict never overwritten; disagreement refused, not silent")

# 6. Same review revising its own per-job verdict follows it (target untouched since the copy).
p = reg([{"id": "A", "type": "build", "status": "code-done"},
         {"id": "R", "type": "review", "status": "running", "reviews": ["A"], "review_verdicts": {"A": "right way"}}])
J.update(noop, path=p)
J.update(lambda d: [j.__setitem__("review_verdicts", {"A": "shortcut"}) for j in d["jobs"] if j["id"] == "R"] and d, path=p)
b = by(p)
chk(b["A"].get("method_verdict") == "shortcut", "a review revising its own verdict updates an untouched copy",
    b["A"].get("method_verdict"))

# 7. Legacy copy (reviewed_by == review, no verdict_copy record) is never
#    overwritten; since JOBSDB-REREVIEW the disagreement refuses the write.
p = reg([{"id": "A", "type": "build", "status": "code-done", "method_verdict": "shortcut", "reviewed_by": "R"},
         {"id": "R", "type": "review", "status": "done", "reviews": ["A"], "review_verdicts": {"A": "right way"}}])
refused = False
try:
    J.update(noop, path=p)
except ValueError:
    refused = True
b = by(p)
chk(refused and b["A"]["method_verdict"] == "shortcut",
    "legacy verdict with no copy record never overwritten; disagreement refused")

# 8. 'mixed ...' single verdict is allowed and never copied.
p = reg([{"id": "A", "type": "build", "status": "code-done"}, {"id": "B", "type": "build", "status": "code-done"},
         {"id": "R", "type": "review", "status": "done", "reviews": ["A", "B"], "method_verdict": "mixed: see review_verdicts",
          "review_verdicts": {"A": "right way", "B": "shortcut"}}])
ok = True
try:
    J.update(noop, path=p)
except ValueError:
    ok = False
b = by(p)
chk(ok and b["A"]["method_verdict"] == "right way" and b["B"]["method_verdict"] == "shortcut",
    "'mixed' summary allowed; per-job verdicts still copied")

# 9. Single verdict, all covered agree -> still copied (old behaviour kept).
p = reg([{"id": "A", "type": "build", "status": "code-done"},
         {"id": "R", "type": "review", "status": "done", "reviews": "A", "method_verdict": "right way (R)"}])
J.update(noop, path=p); b = by(p)
chk(b["A"].get("method_verdict") == "right way (R)", "single agreeing verdict still copied (string reviews)")

print("ALL PASS" if not fails else f"FAILED {fails}")
sys.exit(1 if fails else 0)
