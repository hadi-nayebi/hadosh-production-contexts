import itertools, sys, copy
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import focus, jobsdb

CP = {"scope":"class","boundary":"all system jobs; out of scope: video jobs and plan blocks",
      "reference":"complete entry passes the gate","known_bad":"claim-less review-of-system refused",
      "live_shape":"live register validates clean","enumeration":"enumeration test over whole class"}
PARTIAL = {"scope":"class","boundary":"no exclusion stated here at all"}

# target jobs for reviews dimension
TARGETS = {
 'T-SYS': {"id":"T-SYS","kind":"system","type":"ops","status":"code-done","request":"H1"},
 'T-VID': {"id":"T-VID","kind":"video","type":"build","status":"code-done","request":"H1","unit":"U1"},
 'T-REVSYS': {"id":"T-REVSYS","type":"review","status":"code-done","request":"H1","unit":"U1","reviews":["T-SYS"]},
 'T-REVVID': {"id":"T-REVVID","type":"review","status":"code-done","request":"H1","unit":"U1","reviews":["T-VID"]},
 'T-CYC-A': {"id":"T-CYC-A","type":"review","status":"code-done","request":"H1","unit":"U1","reviews":["T-CYC-B"]},
 'T-CYC-B': {"id":"T-CYC-B","type":"review","status":"code-done","request":"H1","unit":"U1","reviews":["T-CYC-A"]},
}
REVIEWS = [None, [], ["T-SYS"], ["T-VID"], ["T-SYS","T-VID"], ["T-REVSYS"], ["T-REVVID"],
           ["T-CYC-A"], ["MISSING"], ["T-SYS","MISSING"], "T-SYS"]
KINDS = [None, "system", "video", "other"]
TYPES = [None, "review", "ops", "build", ["review","build"], ["ops","review"]]
REQS = [None, "H132", ["H132"]]   # request / requests-list spelling
IDS = ["REV-X", "SYS-X", "PLAIN-X", "REV-DASH-X"]
UNITS = [None, "U1"]
PROOFS = [None, CP, PARTIAL]

mismatch_reg = mismatch_noreg = total = 0
examples = []
for kind, typ, req, jid, unit, reviews, proof in itertools.product(KINDS,TYPES,REQS,IDS,UNITS,REVIEWS,PROOFS):
    j = {"id":jid, "status":"scheduled"}
    if kind: j["kind"]=kind
    if typ: j["type"]=typ
    if isinstance(req,list): j["requests"]=req
    elif req: j["request"]=req
    if unit: j["unit"]=unit
    if reviews is not None: j["reviews"]=reviews
    if proof: j["claim_proof"]=copy.deepcopy(proof)
    reg = {"requests":[{"id":"H132"}], "jobs":[copy.deepcopy(t) for t in TARGETS.values()]+[copy.deepcopy(j)]}
    total += 1
    validate_ok = not focus.claim_proof_problems(j, reg)   # jobsdb.validate predicate
    gated_reg = bool(focus.gated_ready([copy.deepcopy(j)], 0, reg))
    gated_noreg = bool(focus.gated_ready([copy.deepcopy(j)], 0))
    if gated_reg != validate_ok:
        mismatch_reg += 1
        if len(examples)<5: examples.append(("reg",kind,typ,req,jid,unit,reviews,bool(proof),gated_reg,validate_ok))
    # fail-closed direction without register: never launch what validate refuses
    if gated_noreg and not validate_ok:
        mismatch_noreg += 1
        if len(examples)<10: examples.append(("noreg-launches-refused",kind,typ,req,jid,unit,reviews,bool(proof)))
print(f"total={total} mismatch_with_reg={mismatch_reg} noreg_launches_refused={mismatch_noreg}")
for e in examples: print(e)

# nested / cycle spot checks + launch_plan
def reg_with(j):
    return {"requests":[{"id":"H132"}], "jobs":[copy.deepcopy(t) for t in TARGETS.values()]+[j]}
nested = {"id":"REV-NEST","type":"review","request":"H132","unit":"U1","status":"scheduled","reviews":["T-REVSYS"]}
print("nested review-of-review-of-system no proof: gated_reg=", bool(focus.gated_ready([nested],0,reg_with(nested))),
      "gated_noreg=", bool(focus.gated_ready([nested],0)),
      "validate_ok=", not focus.claim_proof_problems(nested, reg_with(nested)))
nested_cp = dict(nested, claim_proof=copy.deepcopy(CP))
print("nested with proof: gated_reg=", bool(focus.gated_ready([nested_cp],0,reg_with(nested_cp))))
cyc = {"id":"REV-CYC","type":"review","request":"H132","unit":"U1","status":"scheduled","reviews":["T-CYC-A"]}
print("cycle target no proof: kind=", focus.job_kind(cyc, reg_with(cyc)),
      "gated_reg=", bool(focus.gated_ready([cyc],0,reg_with(cyc))),
      "validate_ok=", not focus.claim_proof_problems(cyc, reg_with(cyc)))
selfrev = {"id":"REV-SELF","type":"review","request":"H132","unit":"U1","status":"scheduled","reviews":["REV-SELF"]}
print("self-review no proof: kind=", focus.job_kind(selfrev, reg_with(selfrev)),
      "gated_reg=", bool(focus.gated_ready([selfrev],0,reg_with(selfrev))),
      "validate_ok=", not focus.claim_proof_problems(selfrev, reg_with(selfrev)))
plan,_ = focus.launch_plan([copy.deepcopy(nested)], 0, 0, n_awaiting_review=0, reg=reg_with(nested))
print("launch_plan nested no proof:", [x["id"] for x in plan])
plan,_ = focus.launch_plan([copy.deepcopy(nested)], 0, 0, n_awaiting_review=0)
print("launch_plan nested no proof, no reg:", [x["id"] for x in plan])

# jobsdb.validate itself: known-bad refused, complete accepted, scheduled open
bad = reg_with(dict(nested, status="running"))
try:
    jobsdb.validate(copy.deepcopy(bad)); print("validate running nested no proof: ACCEPTED (bad)")
except ValueError as e: print("validate running nested no proof: refused:", str(e)[:90])
good = reg_with(dict(nested_cp, status="running"))
# targets code-done system without proof would trip validate; mark targets done
for t in good["jobs"][:-1]: t["status"]="done"
try:
    jobsdb.validate(copy.deepcopy(good)); print("validate running nested with proof: accepted")
except ValueError as e: print("validate running nested with proof: refused:", str(e)[:90])
sched = reg_with(dict(nested, status="scheduled"))
for t in sched["jobs"][:-1]: t["status"]="done"
try:
    jobsdb.validate(copy.deepcopy(sched)); print("validate scheduled nested no proof: accepted (registration open)")
except ValueError as e: print("validate scheduled: refused:", str(e)[:90])

# live register shape
live = jobsdb.read()
jobsdb.validate(copy.deepcopy(live)); print("live register validate: OK,", len(live["jobs"]), "jobs")
mm = [j["id"] for j in live["jobs"] if j.get("status") in ("scheduled","running","code-done")
      and bool(focus.gated_ready([j],0,live)) != (not focus.claim_proof_problems(j,live))]
print("live gated-vs-validate mismatches:", mm)
