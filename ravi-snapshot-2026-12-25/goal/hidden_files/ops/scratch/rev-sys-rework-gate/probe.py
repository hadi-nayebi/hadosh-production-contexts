import itertools, sys, os, copy
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import focus as F, jobsdb
# whole-class consistency: gated_ready (no reg) vs validate/hygiene predicate (with reg)
target_sys={"id":"SYS-T","type":"ops","kind":"system","request":"H1","status":"code-done"}
target_vid={"id":"U1-T","type":"build","kind":"video","request":"H1","status":"code-done","unit":"U1"}
mismatch=[]
n=0
for kind,typ,reqmode,jid,unit,reviews in itertools.product(
  (None,"system","video"),
  ("build","ops","review","research","publish",None,["build","review"],["ops","review"]),
  ("none","request","requests"),
  ("SYS-X","U1-X","REV-X","WIP-X","CI-X"),
  (None,"U1","U5"),
  (None,["SYS-T"],["U1-T"],["SYS-T","U1-T"])):
    j={"id":jid,"type":typ,"status":"scheduled"}
    if kind: j["kind"]=kind
    if reqmode=="request": j["request"]="H132"
    if reqmode=="requests": j["requests"]=["H132"]
    if unit: j["unit"]=unit
    if reviews: j["reviews"]=reviews
    reg={"jobs":[target_sys,target_vid,copy.deepcopy(j)]}
    n+=1
    gated = j["id"] not in [x["id"] for x in F.gated_ready([copy.deepcopy(j)],0)]
    needs_reg = bool(F.claim_proof_problems(copy.deepcopy(j),reg))
    if gated != needs_reg:
        mismatch.append((kind,typ,reqmode,jid,unit,reviews,gated,needs_reg,F.job_kind(j),F.job_kind(j,reg)))
print(f"combos={n} mismatches={len(mismatch)}")
for m in mismatch[:20]: print(m)
# live instances
live=jobsdb.read(); byid={j["id"]:j for j in live["jobs"]}
live_bad=[]
for j in live["jobs"]:
    if j.get("status") in ("scheduled","running","code-done"):
        gated = j["id"] not in [x["id"] for x in F.gated_ready([copy.deepcopy(j)],0)]
        needs = bool(F.claim_proof_problems(copy.deepcopy(j),live))
        if gated!=needs: live_bad.append((j["id"],j.get("status"),j.get("type"),j.get("kind"),j.get("unit"),j.get("reviews"),gated,needs))
print("live mismatches",live_bad)
