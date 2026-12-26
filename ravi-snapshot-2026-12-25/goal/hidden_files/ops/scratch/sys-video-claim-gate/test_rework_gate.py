"""SYS-REWORK-GATE proof: system jobs name their proven check before launch.

Mechanical enumeration test over the gate's whole stated boundary (every
kind/type/request/id/unit/reviews-target combination, launch filtering
asserted equal to the jobsdb.validate predicate), the six shortcut system entries of the
01:41-03:41 window as known-bads from the live register, a right-way
reference entry, gated_ready launch filtering, jobsdb refusal at
running/code-done, and the drift r_hygiene flag. Boundary (focus.py):
register jobs that are system work; out of scope: video jobs, plan blocks
with no request/kind, scheduled registration, truth of the named proof.
Run: python3 test_rework_gate.py"""
import copy, itertools, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import focus as F
import jobsdb
import drift_check as D

ok = True
def chk(c, msg):
    global ok
    print(('PASS ' if c else 'FAIL ') + msg)
    ok &= bool(c)

CP = {"scope": "class",
      "boundary": "Every DO NOW order template in live ops modules. Out of scope: review-launch orders.",
      "reference": "WIP-STAGES-LIVE-6 whole-class table entry passes",
      "known_bad": "WIP-STAGES-LIVE-5 throughput cut order at 3 awaiting review",
      "live_shape": "Live register/dashboard order templates extracted by AST",
      "enumeration": "roles/test_roles_fix.py AST enumeration test over all order templates"}

# --- reference passes; each missing/weakened field fails (enumerate fields) ---
ref = {"id": "SYS-REF", "type": "ops", "kind": "system", "request": "H132",
       "status": "scheduled", "claim_proof": dict(CP)}
chk(F.claim_proof_problems(ref) == [], "reference: complete class claim_proof passes")
for f in ("scope", "boundary", "reference", "known_bad", "live_shape", "enumeration"):
    j = copy.deepcopy(ref); del j["claim_proof"][f]
    chk(F.claim_proof_problems(j), f"known-bad: claim_proof without {f} flagged")
j = copy.deepcopy(ref); j["claim_proof"]["boundary"] = "Every order template in live ops modules, all of them"
chk(F.claim_proof_problems(j), "known-bad: boundary with no out-of-scope flagged")
j = copy.deepcopy(ref); j["claim_proof"]["enumeration"] = "checked a few cases by hand in a test"
chk(F.claim_proof_problems(j), "known-bad: class claim with hand-picked cases, no enumeration, flagged")
j = copy.deepcopy(ref); j["claim_proof"] = dict(CP, scope="single"); del j["claim_proof"]["enumeration"]
chk(F.claim_proof_problems(j) == [], "single-scope claim needs no enumeration test")
j = copy.deepcopy(ref); del j["claim_proof"]
chk(F.claim_proof_problems(j) == ["no claim_proof"], "known-bad: no claim_proof at all flagged")

# --- mechanical enumeration of the boundary: kind x type x request x id ---
# Spec restated: explicit kind system => gated; explicit kind video => never;
# no kind + no request => plan block, exempt; no kind + request => gated iff
# inferred system (SYS- id, or type ops which job_kind classes system) and
# not when inferred video (U1- id, unit U1, non-ops type).
n = bad_n = 0
for kind, typ, req, jid in itertools.product(
        ("system", "video", None),
        ("build", "ops", "review", "research", "publish", None, ["build", "review"]),
        (True, False), ("SYS-X", "U1-X")):
    j = {"id": jid, "type": typ, "unit": "U1", "status": "scheduled"}
    if kind: j["kind"] = kind
    if req: j["request"] = "H132"
    want = kind == "system" or (kind is None and req and (jid == "SYS-X" or typ == "ops"))
    n += 1
    if F.needs_claim_proof(j) != want:
        bad_n += 1
        chk(False, f"enumeration: kind={kind} type={typ} request={req} id={jid} "
                   f"needs={F.needs_claim_proof(j)} want={want}")
chk(bad_n == 0, f"enumeration: {n} kind/type/request/id combinations classified as specified")

# --- six historical known-bads from the live register ---
live = jobsdb.read()
byid = {j["id"]: j for j in live["jobs"]}
for jid in ("DASH-V2", "SYS-DASH-SPLIT", "DASH-FIX-RATE-WIP",
            "DASH-FIX-ESTIMATE-RECUR", "REV-ROLES", "REV-ROLES-FIX"):
    chk(F.claim_proof_problems(byid[jid], live),
        f"known-bad: {jid} (shortcut, 01:41-03:41 window) flagged by the gate")

# --- launch filtering through gated_ready at every review count ---
sys_bad = {"id": "SYS-BAD", "type": "ops", "kind": "system", "request": "H132"}
vid = {"id": "U1-V", "type": "build", "kind": "video", "request": "H121", "unit": "U1"}
block = {"id": "BLD1", "type": "build", "units": ["U1"], "status": "waiting"}
for n_rev in (0, 2, 3, None):
    ids = [j["id"] for j in F.gated_ready([sys_bad, ref, vid, block], n_rev)]
    chk("SYS-BAD" not in ids, f"gated_ready n_rev={n_rev}: unproven system job never launch-ordered")
    chk("U1-V" in ids or n_rev == 3, f"gated_ready n_rev={n_rev}: video job not claim-gated")
    chk("BLD1" in ids or n_rev == 3, f"gated_ready n_rev={n_rev}: plan block out of scope")
chk([j["id"] for j in F.gated_ready([ref], 2)] == ["SYS-REF"],
    "gated_ready: proven system job launches when review column has room")

# --- jobsdb refusal: scheduled may register, running/code-done may not ---
def reg_with(job):
    return {"requests": [{"id": "H132"}], "jobs": [job]}
for status, want_raise in (("scheduled", False), ("running", True), ("code-done", True)):
    j = dict(sys_bad, status=status, skills=[])
    try:
        jobsdb.validate(reg_with(j)); raised = False
    except ValueError:
        raised = True
    chk(raised == want_raise, f"jobsdb validate: system job {status} without claim_proof "
                              f"{'refused' if want_raise else 'registrable'}")
chk(jobsdb.validate(reg_with(dict(ref, status="running"))) is not None,
    "jobsdb validate: running system job with complete claim_proof passes")
chk(jobsdb.validate(copy.deepcopy(live)) is not None,
    "live shape: live register validates under the gate")
broken = copy.deepcopy(live)
for j in broken["jobs"]:
    if j["id"] == "SYS-REWORK-GATE":
        # Pin the lifecycle state the gate enforces: this job later became
        # superseded (historical, not refused), which made the known-bad
        # depend on when the test ran instead of on the gate (04:52 CI).
        j["status"] = "running"
        j.pop("claim_proof", None)
try:
    jobsdb.validate(broken); raised = False
except ValueError:
    raised = True
chk(raised, "live shape known-bad: live register with SYS-REWORK-GATE claim_proof removed refused")

# --- drift flag: ready scheduled system job lacking proof gets the order ---
def ctx(jobs):
    return {"reg": {"focus": {"unit": "U1"}, "jobs": jobs}}
ready_bad = dict(sys_bad, status="scheduled", unit="U1", depends_on=[])
f = D.r_hygiene(ctx([ready_bad]))
chk(len(f) == 1 and "DO NOW:" in f[0]["order"] and "claim_proof" in f[0]["order"],
    "r_hygiene: ready system job without claim_proof flagged with binding order")
chk(D.r_hygiene(ctx([dict(ref, unit="U1", depends_on=[])])) == [],
    "r_hygiene: ready system job with claim_proof clean")
chk(D.r_hygiene(ctx([dict(ready_bad, unit="U5")])) == [],
    "r_hygiene: out-of-focus scheduled system job not flagged")
chk(D.r_hygiene(ctx([dict(ready_bad, depends_on=["NOPE"]),
                     {"id": "NOPE", "status": "running", "type": "build",
                      "kind": "video", "unit": "U1", "worker": "w", "est_min": 5,
                      "skills": [os.path.expanduser("~/workspace/custom-skills/worker_ops/SKILL.md")]}])) == [],
    "r_hygiene: dependencies-open system job not flagged yet")

# --- REV-SYS-REWORK-GATE: one predicate, one context, whole class ---
# gated_ready(..., reg) inclusion must equal "validate would not refuse it
# running" = no claim_proof_problems(j, reg), for every combination of the
# dimensions job_kind/needs_claim_proof read, incl. the reviews target.
TARGETS = {"system": ["SYS-T"], "video": ["U1-T"], "mixed": ["SYS-T", "U1-T"],
           "none": [], "missing": ["NOPE"]}
base_jobs = [{"id": "SYS-T", "type": "ops", "kind": "system", "status": "code-done"},
             {"id": "U1-T", "type": "build", "kind": "video", "unit": "U1", "status": "code-done"}]
n = bad_n = 0
for kind, typ, req, jid, unit, tgt, proof in itertools.product(
        ("system", "video", None),
        ("build", "ops", "review", "research", "publish", None, ["build", "review"]),
        (True, False), ("SYS-X", "U1-X", "REV-X"), ("U1", "U5", None),
        TARGETS, (True, False)):
    j = {"id": jid, "type": typ, "status": "scheduled", "reviews": TARGETS[tgt]}
    if kind: j["kind"] = kind
    if req: j["request"] = "H132"
    if unit: j["unit"] = unit
    if proof: j["claim_proof"] = dict(CP)
    reg = {"requests": [{"id": "H132"}], "jobs": base_jobs + [j]}
    launch = bool(F.gated_ready([j], 0, reg))
    validate_ok = not F.claim_proof_problems(j, reg)
    n += 1
    if launch != validate_ok:
        bad_n += 1
        if bad_n <= 5:
            chk(False, f"one-predicate: kind={kind} type={typ} req={req} id={jid} "
                       f"unit={unit} reviews={tgt} proof={proof} launch={launch} validate_ok={validate_ok}")
chk(bad_n == 0, f"one-predicate enumeration: {n} kind/type/request/id/unit/reviews/proof "
                f"combinations, gated_ready == validate predicate")

# known-bad from the review, known-goods beside it
rev_sys = {"id": "REV-WIP-X", "type": "review", "unit": "U1", "request": "H132",
           "status": "scheduled", "reviews": ["SYS-T"]}
reg = {"requests": [{"id": "H132"}], "jobs": base_jobs + [rev_sys]}
chk(F.gated_ready([rev_sys], 0, reg) == [] and F.claim_proof_problems(rev_sys, reg),
    "known-bad REV-WIP-X: review-of-system without claim_proof filtered, as validate refuses")
chk(F.gated_ready([rev_sys], 0) == [],
    "known-bad REV-WIP-X: no register context fails closed, never launch-ordered")
chk(F.gated_ready([dict(rev_sys, claim_proof=dict(CP))], 0, reg) != []
    and F.gated_ready([dict(rev_sys, claim_proof=dict(CP))], 0) != [],
    "reference: review-of-system with complete claim_proof launches")
rev_vid = dict(rev_sys, id="REV-U1-X", reviews=["U1-T"])
chk(F.gated_ready([rev_vid], 0, reg) != [] and not F.claim_proof_problems(rev_vid, reg),
    "reference: review-of-video without claim_proof is video, not claim-gated")
nested = {"id": "REV-NEST", "type": "review", "unit": "U1", "request": "H132",
          "status": "scheduled", "reviews": ["REV-WIP-X"]}
reg_n = {"requests": [{"id": "H132"}], "jobs": base_jobs + [rev_sys, nested]}
chk(F.gated_ready([nested], 0, reg_n) == [] and F.claim_proof_problems(nested, reg_n),
    "known-bad nested: review-of-review-of-system filtered identically")
try:
    jobsdb.validate({"requests": [{"id": "H132"}],
                     "jobs": base_jobs + [dict(rev_sys, status="running", skills=[])]})
    raised = False
except ValueError:
    raised = True
chk(raised, "known-bad REV-WIP-X: jobsdb validate refuses it running (same answer as gated_ready)")

# live shape: 0 launch-vs-validate mismatches on live jobs
live_bad = [j["id"] for j in live["jobs"]
            if j.get("status") in ("scheduled", "running", "code-done")
            and bool(F.gated_ready([j], 0, live)) != (not F.claim_proof_problems(j, live))]
chk(live_bad == [], f"live shape: 0 gated_ready-vs-validate mismatches on live jobs {live_bad}")

print("ALL PASS" if ok else "FAILURES")
sys.exit(0 if ok else 1)
