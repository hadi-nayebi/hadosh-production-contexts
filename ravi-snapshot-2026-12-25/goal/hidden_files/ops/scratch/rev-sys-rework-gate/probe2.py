import sys,os,copy
sys.path.insert(0,os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import focus as F, jobsdb, drift_check as D
sys_bad={"id":"SYS-BAD","type":"ops","kind":"system","request":"H132","unit":"U1","skills":[],"est_min":5,"worker":"w"}
for st in ("scheduled","held","running","code-done","done","superseded","waiting_blender_admission"):
    j=dict(sys_bad,status=st)
    if st=="held": j["hold"]="x"
    try: jobsdb.validate({"requests":[{"id":"H132"}],"jobs":[j]}); r="allowed"
    except Exception as e: r=f"refused: {e}"
    print(st,r)
# review-of-system live-shaped: hygiene vs gated_ready contradiction
rev={"id":"REV-WIP-X","type":"review","request":"H135","unit":"U1","status":"scheduled","depends_on":[],"reviews":["SYS-T"]}
target={"id":"SYS-T","type":"ops","kind":"system","request":"H132","status":"code-done","unit":"U1","claim_proof":{"scope":"single","boundary":"one case only. Out of scope: all else","reference":"reference case passes here","known_bad":"known bad case fails here","live_shape":"live register shape tested"}}
reg={"focus":{"unit":"U1"},"jobs":[target,rev]}
print("gated_ready includes REV-WIP-X:", [j["id"] for j in F.gated_ready([copy.deepcopy(rev)],0)])
print("hygiene:", [(f["rule"],f["evidence"]) for f in D.r_hygiene({"reg":reg})])
try: jobsdb.validate({"requests":[{"id":"H135"}],"jobs":[target,dict(rev,status="running",skills=[],est_min=5,worker="w")]})
except Exception as e: print("validate running review:",e)
