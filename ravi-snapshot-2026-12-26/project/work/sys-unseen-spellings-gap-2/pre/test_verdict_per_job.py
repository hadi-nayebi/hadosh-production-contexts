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
            j["finished_at"] = "2026-12-25T06:00:00-05:00"   # verdict write carries its timestamp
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
J.update(lambda d: [j.update(review_verdicts={"A": "shortcut"},
                             finished_at="2026-12-25T06:05:00-05:00") for j in d["jobs"] if j["id"] == "R"] and d, path=p)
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

# 10. SYS-REVIEW-TIMESTAMP-WINDOW: a new/changed verdict without finished_at is
# refused by name (throughput cannot window it); historical untouched verdicts
# and copies of already-given verdicts are never refused.
def refused_write(jobs, fn):
    p = reg(jobs)
    def stamped(d):
        # started/kind gate (SYS-STARTED-KIND-AT-LAUNCH): stamp only jobs
        # this edit moves into a gated status; verdict fixtures test the
        # verdict timestamp gate, not this one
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
        J.update(stamped, path=p)
        return None
    except ValueError as e:
        return str(e)

A = {"id": "A", "type": "build", "status": "code-done"}
for name, rev in [
        ("review_verdicts, no timestamp", {"review_verdicts": {"A": "shortcut"}}),
        ("review_verdicts, started_at only", {"review_verdicts": {"A": "shortcut"},
                                              "started_at": "2026-12-25T06:00:00-05:00"}),
        ("review_verdicts, garbage finished_at", {"review_verdicts": {"A": "shortcut"},
                                                  "finished_at": "soon"}),
        ("method_verdict, no timestamp", {"method_verdict": "shortcut"}),
        ("mixed method_verdict, no timestamp", {"method_verdict": "mixed: 1 shortcut",
                                                "review_verdicts": {"A": "shortcut"}})]:
    msg = refused_write([dict(A)], lambda d, rev=rev: d["jobs"].append(
        {"id": "R", "type": "review", "status": "done", "reviews": ["A"], **rev}) or d)
    chk(msg is not None and "R:" in msg and "finished_at" in msg,
        f"new verdict refused by name: {name}", msg)
for name, ts in [("finished_at", "2026-12-25T06:10:00-05:00"), ("finished", "2026-12-25T06:10:00-05:00"),
                 ("closed_at", "2026-12-25T06:10:00-05:00"), ("finished_at", 1798210200)]:
    msg = refused_write([dict(A)], lambda d, ts=ts, name=name: d["jobs"].append(
        {"id": "R", "type": "review", "status": "done", "reviews": ["A"],
         "review_verdicts": {"A": "shortcut"}, name: ts}) or d)
    chk(msg is None, f"new verdict with {name}={ts!r} accepted", msg)
# review_verdicts on a non-review job is consumed by throughput too
msg = refused_write([dict(A)], lambda d: d["jobs"].append(
    {"id": "B", "type": "build", "status": "done", "review_verdicts": {"A": "shortcut"}}) or d)
chk(msg is not None and "B:" in msg, "review_verdicts on a build without finished_at refused", msg)
# historical timeless verdict: unchanged and unrelated writes pass; changing or
# clearing it without recording finished_at is refused
hist = [dict(A), {"id": "R", "type": "review", "status": "done", "reviews": ["A"],
                  "review_verdicts": {"A": "shortcut"}}]
chk(refused_write(hist, noop) is None, "historical timeless verdict, noop write passes")
chk(refused_write(hist, lambda d: [j.__setitem__("task", "note") for j in d["jobs"] if j["id"] == "R"] and d) is None,
    "historical timeless verdict, unrelated edit passes")
msg = refused_write(hist, lambda d: [j.__setitem__("review_verdicts", {"A": "right way"})
                                     for j in d["jobs"] if j["id"] == "R"] and d)
chk(msg is not None and "R:" in msg, "changing a timeless verdict without finished_at refused", msg)
msg = refused_write(hist, lambda d: [j.pop("review_verdicts") for j in d["jobs"] if j["id"] == "R"] and d)
chk(msg is not None and "R:" in msg, "clearing a timeless verdict without finished_at refused", msg)
# copy of an already-given historical verdict landing on the target is derived
p = reg(hist); J.update(noop, path=p)
chk(by(p)["A"].get("method_verdict") == "shortcut",
    "historical verdict copy lands on target, not refused", by(p)["A"].get("method_verdict"))
# hand-written method_verdict on a target: needs a timestamped reviewer
msg = refused_write([dict(A)], lambda d: [j.__setitem__("method_verdict", "shortcut") for j in d["jobs"]] and d)
chk(msg is not None and "A:" in msg, "hand method_verdict with no reviewer refused", msg)
msg = refused_write([dict(A), {"id": "R", "type": "review", "status": "done", "reviews": ["A"]}],
                    lambda d: [j.update(method_verdict="shortcut", reviewed_by="R")
                               for j in d["jobs"] if j["id"] == "A"] and d)
chk(msg is not None and "A:" in msg, "hand method_verdict, timeless reviewer refused", msg)
msg = refused_write([dict(A), {"id": "R", "type": "review", "status": "done", "reviews": ["A"],
                               "finished_at": "2026-12-25T06:10:00-05:00"}],
                    lambda d: [j.update(method_verdict="shortcut", reviewed_by="R")
                               for j in d["jobs"] if j["id"] == "A"] and d)
chk(msg is None, "hand method_verdict, timestamped reviewer accepted", msg)
# becoming a review while carrying a verdict needs the timestamp too
msg = refused_write([{"id": "A", "type": "build", "status": "done", "method_verdict": "shortcut"}],
                    lambda d: [j.__setitem__("type", "review") for j in d["jobs"]] and d)
chk(msg is not None and "A:" in msg, "type change to review carrying verdict, no finished_at refused", msg)

# 11. SYS-REVIEW-TIMESTAMP-WINDOW-2: timestamp VALUE shapes x field
# precedence x reviewer type. Guard and consumer read the same first truthy
# field and accept the same finite sane values; every bad shape is refused
# by name, never windowed exact at a time no window contains.
import math, time as _time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import throughput as T
VALID = "2026-12-25T06:10:00-05:00"
bad_shapes = [-1, 0, math.inf, -math.inf, math.nan, True, False, "soon", "-1",
              "0", "inf", "nan", "1e9", 1, 946684799, 1e308, ["2026-12-25"],
              {"t": 1798210200}, "1798210200000",
              "1960-01-01T00:00:00-05:00", "9999-12-31T00:00:00-05:00",
              _time.time() + 2 * 86400]
for v in bad_shapes:
    msg = refused_write([dict(A)], lambda d, v=v: d["jobs"].append(
        {"id": "R", "type": "review", "status": "done", "reviews": ["A"],
         "review_verdicts": {"A": "shortcut"}, "finished_at": v}) or d)
    chk(msg is not None and "R:" in msg and "finished_at" in msg,
        f"invalid finished_at={v!r} refused by name", msg)
# precedence: first truthy field wins for READING, identical to
# throughput.t_finish (guard/consumer matrix below). WRITING is stricter
# (SYS-VERDICT-PRECEDENCE-FUTURE-GATE, Dec 26 2026): garbage/bool in any
# TIME_FIELDS field is refused at the write edge even when precedence
# would shadow it -- future_stamp_problems refuses setting it,
# timestamp_order_problems names it, and finished_at_problems refuses
# entering done with garbage in either finished spelling
# (SYS-FINISHED-AT-ON-DONE). Tolerating shadowed garbage would let a
# record carry a value every later spelling migration or precedence
# change could promote into the read position; live census Dec 26:
# 0 garbage values in any TIME_FIELDS field, 0 valid+garbage finish
# pairs, so refusing breaks nothing recorded. Pre-existing pairs stay
# history: unrelated edits pass, check names them, correcting passes.
# Absent placeholders (0/''/None) are not garbage: consumers fall
# through them and normalize() canonicalises the legacy spelling.
for name, fields, ok in [
        ("garbage finished_at + valid finished", {"finished_at": "soon", "finished": VALID}, False),
        ("bool finished_at + valid finished", {"finished_at": True, "finished": VALID}, False),
        ("-1 finished_at + valid finished", {"finished_at": -1, "finished": VALID}, False),
        ("inf finished + valid closed_at", {"finished": math.inf, "closed_at": VALID}, False),
        ("valid finished_at + garbage finished (shadowed garbage refused at source)",
         {"finished_at": VALID, "finished": "soon"}, False),
        ("valid finished_at + False finished (shadowed bool refused at source)",
         {"finished_at": VALID, "finished": False}, False),
        ("valid finished_at + garbage closed_at (shadowed garbage refused at source)",
         {"finished_at": VALID, "closed_at": "soon"}, False),
        ("0 finished_at + valid finished (falsy falls through)", {"finished_at": 0, "finished": VALID}, True),
        ("'' finished_at + valid finished", {"finished_at": "", "finished": VALID}, True),
        ("None finished_at + valid finished", {"finished_at": None, "finished": VALID}, True),
        ("False finished_at + valid finished (bool is garbage, not absent)",
         {"finished_at": False, "finished": VALID}, False),
        ("epoch string", {"finished_at": "1798210200"}, True),
        ("epoch string, whitespace", {"finished_at": " 1798210200 "}, True),
        ("ISO with UTC suffix", {"finished_at": "2026-12-25 11:10 UTC"}, True),
        ("epoch float", {"finished_at": 1798210200.5}, True),
        ("lower bound 2000-01-01", {"finished_at": 946684800}, True)]:
    msg = refused_write([dict(A)], lambda d, fields=fields: d["jobs"].append(
        {"id": "R", "type": "review", "status": "done", "reviews": ["A"],
         "review_verdicts": {"A": "shortcut"}, **fields}) or d)
    chk((msg is None) == ok and (ok or "R:" in msg),
        f"precedence/shape: {name} -> {'accepted' if ok else 'refused by name'}", msg)
# guard vs consumer agreement over the whole matrix: accepted by the guard
# iff throughput windows it exact (no start/target fallback in these dicts)
matrix = [{"finished_at": v} for v in bad_shapes + [VALID, 1798210200, "1798210200"]] + [
    {"finished_at": "soon", "finished": VALID}, {"finished_at": True, "finished": VALID},
    {"finished_at": -1, "finished": VALID}, {"finished_at": VALID, "finished": "soon"},
    {"finished_at": False, "finished": VALID}, {"finished_at": VALID, "finished": False},
    {"finished_at": 0, "finished": VALID}, {"finished": VALID}, {"closed_at": VALID}, {}]
for fields in matrix:
    guard = J._finish_time(dict(fields)) is not None
    t, approx = T.verdict_time({"type": "review", **fields})
    chk(guard == (t is not None and not approx),
        f"guard/consumer agree on {fields!r}", (guard, t, approx))
# fake reviewer: reviewed_by must name a review job, whatever its finish
for rtype in ["build", "research", "ops", "publish", "research+build",
              "review+build", "Review", None]:
    fake = {"id": "FAKE", "status": "done", "finished_at": VALID}
    if rtype is not None:
        fake["type"] = rtype
    msg = refused_write([dict(A), fake],
                        lambda d: [j.update(method_verdict="shortcut", reviewed_by="FAKE")
                                   for j in d["jobs"] if j["id"] == "A"] and d)
    chk(msg is not None and "A:" in msg and "not a review" in msg,
        f"hand method_verdict, reviewed_by type={rtype!r} refused by name", msg)
msg = refused_write([dict(A)], lambda d: [j.update(method_verdict="shortcut", reviewed_by="A")
                                          for j in d["jobs"]] and d)
chk(msg is not None and "A:" in msg, "hand method_verdict, self as reviewer refused", msg)
# copy exemption does not launder a fake reviewer either
msg = refused_write([dict(A), {"id": "FAKE", "type": "build", "status": "done",
                               "finished_at": VALID,
                               "review_verdicts": {"A": "shortcut"}}],
                    lambda d: [j.update(method_verdict="shortcut", reviewed_by="FAKE")
                               for j in d["jobs"] if j["id"] == "A"] and d)
chk(msg is not None and "A:" in msg, "already-given verdict from a non-review does not exempt", msg)

# method_verdict on a review and non-string reviewed_by: same refusal
for v in [-1, math.inf, math.nan, True, "soon"]:
    msg = refused_write([dict(A)], lambda d, v=v: d["jobs"].append(
        {"id": "R", "type": "review", "status": "done", "reviews": ["A"],
         "method_verdict": "shortcut", "finished_at": v}) or d)
    chk(msg is not None and "R:" in msg, f"method_verdict finished_at={v!r} refused", msg)
for rb in [123, ["R"], {"id": "R"}]:
    msg = refused_write([dict(A)], lambda d, rb=rb: [j.update(
        method_verdict="shortcut", reviewed_by=rb) for j in d["jobs"]] and d)
    chk(msg is not None and "A:" in msg, f"reviewed_by={rb!r} refused by name", msg)

print("ALL PASS" if not fails else f"FAILED {fails}")
sys.exit(1 if fails else 0)
