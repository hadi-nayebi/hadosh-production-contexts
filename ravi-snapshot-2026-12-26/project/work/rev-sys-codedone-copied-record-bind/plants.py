import copy, json, os, sys, tempfile
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
CP=dict(scope="single",boundary="in scope: probe; out of scope: rest",reference="U3-COMPARE-HARDEN-2 code-done refusal Dec 26 2026",known_bad="copied record enters code-done with zero own entries",live_shape="held build job carrying a copied code_done record")
LOG=os.path.join(tempfile.mkdtemp(),"bind.log"); open(LOG,"w").write("LIVE problems 479 intended 0\n")
def derived(c): return dict(claim=c,source="probe",basis="rows",cwd="OPS",command="python3 jobsdb.py check",log=LOG)
COPIED=dict(derived=[derived("probes: 13 silent PASS")],hostile=[dict(shape="missing",result="refused by name: probe")])
BOUND=dict(derived=[derived("LIVE problems 479 intended 0")],hostile=[dict(shape="missing",result="refused by name: probe")])
def job(**kw):
 j=dict(id="PROBE-BUILD",type="build",status="held",worker="p",est_min=5,claim_proof=copy.deepcopy(CP),started_at="2026-12-26T01:00:00-05:00",kind="system",hold="probe hold waiting gate")
 j.update(kw); return j
REV=dict(id="REV-PROBE-BUILD",type="review",status="scheduled",reviews=["PROBE-BUILD"],est_min=5,claim_proof=copy.deepcopy(CP))
def run(before,mut):
 fd,path=tempfile.mkstemp(suffix=".json");os.write(fd,json.dumps({"requests":[],"jobs":before}).encode());os.close(fd)
 try: jobsdb.update(mut,path=path); return True,""
 except ValueError as e: return False,str(e)
 finally: os.unlink(path)
def src(rec): return job(id="PROBE-SOURCE",status="done",code_done=copy.deepcopy(rec),finished_at="2026-12-26T02:00:00-05:00")
fails=[]
def chk(name,got,want,msg=""):
 print(("PASS " if got==want else "FAIL ")+name+f" got={'accept' if got else 'refuse'} want={'accept' if want else 'refuse'}"+("" if got==want else " "+msg[:240]))
 if got!=want: fails.append(name)
# 1 bound pure copy, zero new
ok,m=run([job(code_done=copy.deepcopy(BOUND)),src(BOUND),copy.deepcopy(REV)],lambda d:d["jobs"][0].update(status="code-done"))
chk("bound pure copy zero new",ok,False,m)
# 2 unbound copy + duplicate copied hostile appended at transition
def mut2(d):
 d["jobs"][0]["code_done"]["hostile"].append(copy.deepcopy(COPIED["hostile"][0]));d["jobs"][0]["status"]="code-done"
ok,m=run([job(code_done=copy.deepcopy(COPIED)),src(COPIED),copy.deepcopy(REV)],mut2)
chk("unbound copy + duplicate copied hostile",ok,False,m)
# 3 unbound copy + hostile copied from a third job (new to record, not own)
third=job(id="PROBE-THIRD",status="done",code_done=dict(derived=[derived("LIVE problems 479 intended 0")],hostile=[dict(shape="other",result="refused by name: third")]),finished_at="2026-12-26T02:00:00-05:00")
def mut3(d):
 d["jobs"][0]["code_done"]["hostile"].append(dict(shape="other",result="refused by name: third"));d["jobs"][0]["status"]="code-done"
ok,m=run([job(code_done=copy.deepcopy(COPIED)),src(COPIED),third,copy.deepcopy(REV)],mut3)
chk("unbound copy + third-job hostile",ok,False,m)
# 4 controls: pure unbound copy refuses; own hostile accepts; new scheduled unbound refuses
ok,m=run([job(code_done=copy.deepcopy(COPIED)),src(COPIED),copy.deepcopy(REV)],lambda d:d["jobs"][0].update(status="code-done"))
chk("control unbound pure copy",ok,False,m)
def mut5(d):
 d["jobs"][0]["code_done"]["hostile"].append(dict(shape="own",result="refused by name: own"));d["jobs"][0]["status"]="code-done"
ok,m=run([job(code_done=copy.deepcopy(COPIED)),src(COPIED),copy.deepcopy(REV)],mut5)
chk("control own hostile",ok,True,m)
ok,m=run([src(COPIED)],lambda d:d["jobs"].append(job(status="scheduled",code_done=copy.deepcopy(COPIED))))
chk("control new scheduled unbound copy",ok,False,m)
# 6 first-record shapes: code_done None present, then unbound record non-entering
ok,m=run([job(code_done=None)],lambda d:d["jobs"][0].update(code_done=copy.deepcopy(COPIED)))
chk("code_done None then unbound record",ok,False,m)
ok,m=run([job(code_done="legacy")],lambda d:d["jobs"][0].update(code_done=copy.deepcopy(COPIED)))
chk("code_done string then unbound record",ok,False,m)
# 7 census: live open build records identical to another job's
live=jobsdb.read(os.path.join(jobsdb.OPS,"jobs.json"))["jobs"]
recs={}
for j in live:
 if isinstance(j.get("code_done"),dict): recs.setdefault(json.dumps(j["code_done"],sort_keys=True),[]).append(j["id"])
dups={k:v for k,v in recs.items() if len(v)>1}
print("CENSUS identical-record groups",len(dups),[v for v in dups.values()])
print("FAILURES:",fails if fails else "none")
raise SystemExit(1 if fails else 0)
