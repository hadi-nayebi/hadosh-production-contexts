#!/usr/bin/env python3
"""Code-done review-entry gate (SYS-CODEDONE-REVIEW-ENTRY, Dec 26 2026).

Enumeration (claim_proof): transition {scheduled, running, held,
waiting_blender_admission, done, superseded, new -> code-done; already
code-done rewrite} x coverage {scheduled review, running review, done
review, verdict recorded, none, wrong target, malformed reviews} x type
{build, research, review, ops, composite} asserting accept/refuse-by-name
for every cell. Plus: same-batch review registration (update and
add-json), near-miss shapes (string/comma-string reviews, padded entry,
review_of, REV- id alone, held review, non-review listing), verdict
shapes, re-type evasion both ways, coverage weakening while code-done
(delete/finish/supersede the review, drop the name, string-ify the list,
remove the verdict) vs replacement/verdict/close passing, legacy
uncovered code-done passing unrelated edits, check naming scope, live
register recount, and the known-bad shape catalogue over the predicate.
Run from OPS: python3 test_code_done_review_entry.py
"""
import copy, json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="live code-done shapes Dec 25 21:39",
          known_bad="code-done with no review naming it accepted",
          live_shape="live jobs.json code-done x reviews shapes")
START = "2026-12-26T03:00:00-05:00"
FINISH = "2026-12-26T04:00:00-05:00"


def job(**kw):
    j = dict(id="PROBE-1", type="build", status="running", worker="probe",
             kind="system", started_at=START, est_min=5,
             claim_proof=copy.deepcopy(CP),
             code_done=dict(derived=[], derived_none="probe",
                            hostile=[], hostile_na="probe"),
             hold="probe hold")
    j.update(kw)
    return j


def review(**kw):
    j = job(id="REV-PROBE-1", type="review", status="scheduled",
            reviews=["PROBE-1"])
    j.update(kw)
    return j


def attempt(prev_jobs, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": prev_jobs}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: mutate(d) and None, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


fails = []


def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {msg}"))
    if not cond:
        fails.append(name)


def gate_refused(msg):
    return "code-done review-entry gate" in msg and "PROBE-1" in msg


# --- enumeration: transition x coverage x type ------------------------------
COVERAGE = {
    "scheduled review": ([review()], {}),
    "running review": ([review(status="running")], {}),
    "done review": ([review(status="done")], {}),
    "verdict recorded": ([], {"method_verdict": "right way",
                               "reviewed_by": "REV-PROBE-1",
                               "finished_at": FINISH}),
    "none": ([], {}),
    "wrong target": ([review(reviews=["OTHER-1"])], {}),
    "malformed reviews": ([review(reviews=["PROBE-1", 42])], {}),
}
# verdict-recorded coverage needs its reviewer present for the verdict
# timestamp gate; that reviewer is done, so coverage is the verdict.
COVERAGE["verdict recorded"][0].append(
    review(status="done", method_verdict="right way", finished_at=FINISH))
COVERED = {"scheduled review", "running review", "verdict recorded"}
TYPES = ("build", "research", "review", "ops", "research+build")
SUBJECT = {"build", "research", "research+build"}
cells = 0
for typ in TYPES:
    for cov, (extra, tkw) in COVERAGE.items():
        for trans in ("scheduled", "running", "held",
                      "waiting_blender_admission", "done", "superseded",
                      "new", "already code-done"):
            cells += 1
            target = job(type=typ, **tkw)
            if trans == "new":
                prev = copy.deepcopy(extra)
                mutate = lambda d, t=target: d["jobs"].append(
                    dict(t, status="code-done"))
            elif trans == "already code-done":
                prev = [dict(target, status="code-done")] \
                    + copy.deepcopy(extra)
                mutate = lambda d: d["jobs"][0].update(note="touched")
            else:
                prev = [dict(target, status=trans)] + copy.deepcopy(extra)
                mutate = lambda d: d["jobs"][0].update(status="code-done")
            ok, msg = attempt(prev, mutate)
            # already code-done = history: unrelated edits always pass
            want = trans == "already code-done" or typ not in SUBJECT \
                or cov in COVERED
            chk(f"enum {typ} {trans}->code-done cov={cov} "
                f"-> {'accept' if want else 'refuse'}",
                ok == want and (want or gate_refused(msg)), msg[:200])
print(f"enumeration cells: {cells}")

# --- same-batch registration --------------------------------------------------
ok, msg = attempt([job()], lambda d: (
    d["jobs"][0].update(status="code-done"), d["jobs"].append(review())))
chk("same-batch scheduled review in update passes", ok, msg[:200])

fd, path = tempfile.mkstemp(suffix=".json")
os.write(fd, json.dumps({"requests": [], "jobs": [job()]}).encode())
os.close(fd)
try:
    jobsdb.add_json({"jobs": [dict(job(), status="code-done"), review()]},
                    path=path)
    chk("same-batch scheduled review in add-json passes", True)
except ValueError as e:
    chk("same-batch scheduled review in add-json passes", False, str(e)[:200])
finally:
    os.unlink(path)

fd, path = tempfile.mkstemp(suffix=".json")
os.write(fd, json.dumps({"requests": [], "jobs": [job()]}).encode())
os.close(fd)
try:
    jobsdb.add_json({"jobs": [dict(job(), status="code-done")]}, path=path)
    chk("add-json code-done without review refuses", False, "accepted")
except ValueError as e:
    chk("add-json code-done without review refuses",
        gate_refused(str(e)), str(e)[:200])
finally:
    os.unlink(path)

# --- near-miss coverage shapes refuse by name ---------------------------------
NEAR = [
    ("reviews string", [review(reviews="PROBE-1")], "string, not a list"),
    ("reviews comma-string", [review(reviews="OTHER-1,PROBE-1")],
     "string, not a list"),
    ("padded entry", [review(reviews=[" PROBE-1 "])], "malformed/padded"),
    ("empty entry beside", [review(reviews=["PROBE-1", ""])],
     "malformed/padded"),
    ("None entry beside", [review(reviews=["PROBE-1", None])],
     "malformed/padded"),
    ("review_of only", [review(reviews=None, review_of="PROBE-1")],
     "review_of"),
    ("REV- id, no reviews", [review(reviews=None)], "does not list it"),
    ("held review", [review(status="held")], "held, not scheduled/running"),
    ("superseded review", [review(status="superseded")],
     "superseded, not scheduled/running"),
    ("non-review listing", [job(id="BUILD-X", reviews=["PROBE-1"])],
     "not review"),
    ("reviews dict", [review(reviews={"PROBE-1": True})], ""),
    ("reviews empty list", [review(reviews=[])], ""),
    ("reviews missing", [review(reviews=None)], "does not list it"),
]
for name, extra, needle in NEAR:
    extra = copy.deepcopy(extra)
    for j in extra:
        if j.get("reviews") is None:
            del j["reviews"]
    ok, msg = attempt([job()] + extra,
                      lambda d: d["jobs"][0].update(status="code-done"))
    chk(f"near miss {name} refuses by name",
        not ok and gate_refused(msg) and needle in msg, msg[:240])

# verdict shapes: only a recorded non-empty string covers
for name, verdict in [("empty", ""), ("blank", "   "), ("None", None),
                      ("int", 42), ("list", ["right way"])]:
    ok, msg = attempt([job(method_verdict=verdict)],
                      lambda d: d["jobs"][0].update(status="code-done"))
    chk(f"verdict {name} does not cover",
        not ok and gate_refused(msg), msg[:200])
ok, msg = attempt(
    [job(method_verdict="shortcut", reviewed_by="REV-PROBE-1",
         finished_at=FINISH),
     review(status="done", method_verdict="shortcut", finished_at=FINISH)],
    lambda d: d["jobs"][0].update(status="code-done"))
chk("recorded shortcut verdict covers (review happened)", ok, msg[:200])

# --- re-type evasion ------------------------------------------------------------
ok, msg = attempt([job()], lambda d: d["jobs"][0].update(
    status="code-done", type="ops"))
chk("re-type build->ops entering code-done refuses",
    not ok and gate_refused(msg), msg[:200])
ok, msg = attempt([job(type="ops", status="code-done")],
                  lambda d: d["jobs"][0].update(type="build"))
chk("re-type ops->build while code-done uncovered refuses",
    not ok and gate_refused(msg), msg[:200])
ok, msg = attempt([job(status="code-done"), review()],
                  lambda d: d["jobs"][0].update(type="ops"))
chk("re-type build->ops while code-done covered passes", ok, msg[:200])

# --- weakening coverage while code-done -----------------------------------------
COVERED_PREV = [job(status="code-done"), review()]
WEAKEN = [
    ("delete the review", lambda d: d["jobs"].pop(1)),
    ("review finishes without verdict",
     lambda d: d["jobs"][1].update(status="done")),
    ("review superseded", lambda d: d["jobs"][1].update(status="superseded")),
    ("review held", lambda d: d["jobs"][1].update(status="held")),
    ("name dropped from reviews",
     lambda d: d["jobs"][1].update(reviews=["OTHER-1"])),
    ("reviews string-ified",
     lambda d: d["jobs"][1].update(reviews="PROBE-1")),
    ("malformed entry added",
     lambda d: d["jobs"][1].update(reviews=["PROBE-1", 42])),
    ("re-type target + delete review",
     lambda d: (d["jobs"][0].update(type="ops"), d["jobs"].pop(1))),
]
for name, mutate in WEAKEN:
    ok, msg = attempt(copy.deepcopy(COVERED_PREV), mutate)
    chk(f"weakening: {name} refuses",
        not ok and gate_refused(msg)
        and "leave this code-done job" in msg, msg[:240])

ok, msg = attempt(copy.deepcopy(COVERED_PREV), lambda d: (
    d["jobs"].pop(1),
    d["jobs"].append(review(id="REV-PROBE-1B"))))
chk("weakening replaced by new scheduled review passes", ok, msg[:200])
ok, msg = attempt(copy.deepcopy(COVERED_PREV), lambda d: d["jobs"][1].update(
    status="done", method_verdict="right way", finished_at=FINISH))
chk("review finishes with verdict passes (verdict covers)", ok, msg[:200])
ok, msg = attempt(copy.deepcopy(COVERED_PREV),
                  lambda d: d["jobs"][1].update(status="running"))
chk("review scheduled->running passes", ok, msg[:200])
ok, msg = attempt(copy.deepcopy(COVERED_PREV),
                  lambda d: d["jobs"][0].update(status="done"))
chk("covered code-done closes to done passes", ok, msg[:200])

VERDICT_PREV = [job(status="code-done", method_verdict="right way",
                    reviewed_by="REV-PROBE-1", finished_at=FINISH),
                review(status="done", method_verdict="right way",
                       finished_at=FINISH)]
ok, msg = attempt(copy.deepcopy(VERDICT_PREV),
                  lambda d: d["jobs"][0].update(note="touched"))
chk("verdict-covered code-done unrelated edit passes", ok, msg[:200])

# deleting / malforming the register itself
ok, msg = attempt(copy.deepcopy(COVERED_PREV), lambda d: d["jobs"].pop(0))
chk("deleting covered code-done job refuses",
    not ok and gate_refused(msg) and "may not be deleted" in msg, msg[:240])
ok, msg = attempt([job(status="code-done")], lambda d: d["jobs"].pop(0))
chk("deleting legacy uncovered code-done job refuses",
    not ok and gate_refused(msg) and "may not be deleted" in msg, msg[:240])
ok, msg = attempt(copy.deepcopy(COVERED_PREV),
                  lambda d: d["jobs"].append(copy.deepcopy(d["jobs"][0])))
chk("duplicate job id refuses by name",
    not ok and "code-done review-entry gate" in msg
    and "duplicate job id" in msg, msg[:240])
ok, msg = attempt(copy.deepcopy(COVERED_PREV),
                  lambda d: d["jobs"].append("not-a-job"))
chk("non-object job entry refuses by name",
    not ok and "code-done review-entry gate" in msg
    and "not an object" in msg, msg[:240])
ok, msg = attempt(copy.deepcopy(COVERED_PREV),
                  lambda d: d["jobs"][0].update(id=["PROBE-1"]))
chk("unhashable job id refuses by name, never crashes",
    not ok and "code-done review-entry gate" in msg
    and "no usable id" in msg, msg[:240])

# legacy uncovered: unrelated edits pass, re-entering refuses
ok, msg = attempt([job(status="code-done")],
                  lambda d: d["jobs"][0].update(note="touched"))
chk("legacy uncovered code-done unrelated edit passes", ok, msg[:200])
ok, msg = attempt([job(status="code-done")],
                  lambda d: d["jobs"][0].update(status="running"))
chk("legacy uncovered code-done back to running passes", ok, msg[:200])

# --- check naming scope -----------------------------------------------------------
reg = {"jobs": [
    job(id="CD-NONE", status="code-done"),
    job(id="CD-STRING", status="code-done"),
    review(id="REV-CD-STRING", reviews="CD-STRING"),
    job(id="CD-COVERED", status="code-done"),
    review(id="REV-CD-COVERED", reviews=["CD-COVERED"]),
    job(id="CD-VERDICT", status="code-done", method_verdict="right way"),
    job(id="CD-OPS", type="ops", status="code-done"),
    job(id="CD-REVIEW", type="review", status="code-done"),
    job(id="CD-PUBLISH", type="publish", status="code-done"),
    job(id="CD-RESEARCH", type="research", status="code-done"),
    job(id="RUN-NONE", status="running"),
    job(id="DONE-NONE", status="done"),
]}
named = [x.split(":")[0] for x in jobsdb.code_done_review_issues(reg)]
chk("check names uncovered code-done build/research only",
    named == ["CD-NONE", "CD-STRING", "CD-RESEARCH"], str(named))
issues = jobsdb.code_done_review_issues(reg)
chk("check names the string-reviews near miss",
    any("REV-CD-STRING" in x and "string, not a list" in x for x in issues),
    str(issues))

# --- live register: recount independently ---------------------------------------
live = jobsdb.read()
recount = []
for j in live["jobs"]:
    if j.get("status") != "code-done":
        continue
    t = j.get("type")
    if not (isinstance(t, str)
            and any(x in t.split("+") for x in ("build", "research"))):
        continue
    v = j.get("method_verdict")
    if isinstance(v, str) and v.strip():
        continue
    covered = False
    for r in live["jobs"]:
        rv = r.get("reviews")
        if r.get("type") == "review" \
                and r.get("status") in ("scheduled", "running") \
                and r.get("id") != j["id"] \
                and isinstance(rv, list) and rv \
                and all(isinstance(x, str) and x and x == x.strip()
                        for x in rv) \
                and j["id"] in rv:
            covered = True
    if not covered:
        recount.append(j["id"])
live_named = [x.split(":")[0] for x in jobsdb.code_done_review_issues(live)]
chk("live issues == independent recount", live_named == recount,
    f"{live_named} vs {recount}")
print("live named:", live_named)
jobsdb.validate(live)
chk("live register validates (history-safe)", True)

# --- known-bad shape catalogue over the predicate ---------------------------------
from known_bad_shapes import assert_all_fail, probe
BASE = {"jobs": [{"id": "PROBE-1", "type": "build", "status": "code-done"},
                 {"id": "REV-PROBE-1", "type": "review",
                  "status": "scheduled", "reviews": ["PROBE-1"]}]}
BEFORE = [{"id": "PROBE-1", "type": "build", "status": "running"}]


def gate_ok(x):
    return isinstance(x, dict) and isinstance(x.get("jobs"), list) \
        and not jobsdb.code_done_review_problems(BEFORE, x)


report = probe(gate_ok, copy.deepcopy(BASE))
print("catalogue:", {s: v["mutants"] for s, v in report.items()})
TYPE_WHY = ("target is covered by the scheduled review, so it passes "
            "whatever its type spelling; subject-ness is also read from "
            "the before job, and type vocabulary is validate()'s read; "
            "equivalent")
STATUS_WHY = ("mutated status is not code-done, so this gate does not "
              "judge it; status vocabulary is validate()'s read; "
              "equivalent")
REVIEW_ID_WHY = ("coverage reads the review's type/status/reviews, not "
                 "its id (only self-coverage is refused); renaming a "
                 "review keeps the same coverage; equivalent")
EXTRA_WHY = ("extra fields/entries are other gates' reads; this gate "
             "reads status/type/id/reviews/method_verdict only; "
             "equivalent")
DELETE_WHY = ("before job is running, not code-done: deleting running "
              "work is a register act outside this gate; deleting a "
              "code-done subject refuses (explicit tests above); "
              "named limit")
allow = {}
for label in ("jobs set []", "jobs entry 0 dropped"):
    allow[("missing_vs_empty" if "set" in label
           else "set_equality_both_ways", label)] = DELETE_WHY
for suffix in ("deleted", "set None", "set []", "set {}", "set ''"):
    allow[("missing_vs_empty", f"jobs.0.type {suffix}")] = TYPE_WHY
    allow[("missing_vs_empty", f"jobs.0.status {suffix}")] = STATUS_WHY
allow[("one_side_only", "jobs first of pair corrupted")] = STATUS_WHY
allow[("proof_not_content_bound",
       "jobs.0.type data mutated, proof untouched")] = TYPE_WHY
allow[("proof_not_content_bound",
       "jobs.0.status data mutated, proof untouched")] = STATUS_WHY
allow[("proof_not_content_bound",
       "jobs.1.id data mutated, proof untouched")] = REVIEW_ID_WHY
for bad in ("'FOO'", "'BUILD'", "' build '", "'build+x'"):
    allow[("enum_and_spelling",
           f"jobs.0.type string -> {bad}")] = TYPE_WHY
for bad in ("'FOO'", "'CODE-DONE'", "' code-done '", "'code-done+x'"):
    allow[("enum_and_spelling",
           f"jobs.0.status string -> {bad}")] = STATUS_WHY
for bad in ("'FOO'", "' REV-PROBE-1 '", "'REV-PROBE-1+x'"):
    allow[("enum_and_spelling",
           f"jobs.1.id string -> {bad}")] = REVIEW_ID_WHY
allow[("enum_and_spelling",
       "jobs.1.id non-ASCII digit suffix")] = REVIEW_ID_WHY
allow[("enum_and_spelling", "jobs.0.type key renamed (typo)")] = TYPE_WHY
allow[("enum_and_spelling",
       "jobs.0.status key renamed (typo)")] = STATUS_WHY
allow[("set_equality_both_ways", "<root> extra entry invented")] = EXTRA_WHY
allow[("set_equality_both_ways", "jobs.0 extra entry invented")] = EXTRA_WHY
allow[("set_equality_both_ways", "jobs.1 extra entry invented")] = EXTRA_WHY
allow[("set_equality_both_ways",
       "jobs.0.type container/entry deleted")] = TYPE_WHY
allow[("set_equality_both_ways",
       "jobs.0.status container/entry deleted")] = STATUS_WHY
allow[("set_equality_both_ways", "jobs.1.reviews extra entry invented")] = (
    "a review may list several jobs; naming one more does not drop "
    "coverage of this one; equivalent")
allow[("identity_swap_count_preserving", "jobs entries 0/1 swapped")] = (
    "register order carries no meaning for coverage; identity is by "
    "id/type/status/reviews; equivalent")
try:
    assert_all_fail(
        gate_ok, copy.deepcopy(BASE), allow_surviving=allow,
        # base input has no evidence record, numeric, span, timestamp,
        # matrix or geometry field for these shapes to mutate; the
        # wrong-container shape (review_of instead of reviews) is
        # probed explicitly in the near-miss tests above
        allow_not_applicable=[
            "declared_evidence_skipped", "bool_fraction_as_int",
            "nonfinite_value", "boundary_and_span", "timestamp_value",
            "matrix_improper", "tolerance_perturbation",
            "wrong_container", "extent_vs_origin"])
    chk("known-bad catalogue assert_all_fail", True)
except AssertionError as e:
    chk("known-bad catalogue assert_all_fail", False, str(e)[:3000])

print(f"\n{'ALL PASS' if not fails else 'FAILURES: ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
