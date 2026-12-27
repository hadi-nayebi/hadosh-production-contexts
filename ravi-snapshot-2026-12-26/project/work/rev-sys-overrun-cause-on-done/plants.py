import copy, json, os, sys, tempfile
OPS=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"); sys.path.insert(0,OPS)
import jobsdb
# census: field spellings/types live
d=json.load(open(os.path.join(OPS,"jobs.json")))
from collections import Counter
print("status",Counter(j.get("status") for j in d["jobs"] if isinstance(j,dict)))
print("est_types",Counter(type(j.get("est_min")).__name__ for j in d["jobs"]))
print("cause_keys",Counter(k for j in d["jobs"] for k in j if "cause" in k.lower()))
print("cause_types",Counter(type(j.get("overrun_cause")).__name__ for j in d["jobs"] if "overrun_cause" in j))
print("start_keys",Counter(k for j in d["jobs"] for k in j if k in ("started_at","started","start","begin_at")))
print("finish_keys",Counter(k for j in d["jobs"] for k in j if k in ("finished_at","finished","closed_at","done_at","ended_at")))
print("open_est_unreadable",sum(1 for j in d["jobs"] if j.get("status") in ("running","code-done","scheduled") and jobsdb._est_value(j) is None))
CP=dict(scope="single",boundary="in: probe; out of scope: rest",reference="r",known_bad="k",live_shape="l")
def job(**kw):
 j=dict(id="PROBE-1",type="ops",status="code-done",worker="p",est_min=10,kind="system",
  started_at="2026-12-26T05:00:00-05:00",finished_at="2026-12-26T05:30:00-05:00",
  claim_proof=copy.deepcopy(CP),hold="probe hold naming blocker"); j.update(kw); return j
def attempt(prev,mut):
 fd,path=tempfile.mkstemp(suffix=".json"); os.write(fd,json.dumps({"requests":[],"jobs":[prev] if prev else []}).encode()); os.close(fd)
 try:
  jobsdb.update(lambda dd: mut(dd) and None,path=path); return True,""
 except ValueError as e: return False,str(e)[:160]
 finally: os.unlink(path)
cases=[
 ("cause alternate spelling overrun-cause",job(**{"overrun-cause":"cpulock queue nine minutes measured"}),lambda dd:dd["jobs"][0].update(status="done")),
 ("cause zero-width padded short",job(overrun_cause="\u200b"*20+"abc"),lambda dd:dd["jobs"][0].update(status="done")),
 ("est string numeric with cause absent",job(est_min="10"),lambda dd:dd["jobs"][0].update(status="done")),
 ("prev est unreadable then close est=30",job(est_min="ten"),lambda dd:dd["jobs"][0].update(status="done",est_min=30)),
 ("prev est missing then close est=30",{k:v for k,v in job().items() if k!="est_min"},lambda dd:dd["jobs"][0].update(status="done",est_min=30)),
 ("done legacy est raised to cover",job(status="done"),lambda dd:dd["jobs"][0].update(est_min=30)),
 ("done legacy started moved later",job(status="done"),lambda dd:dd["jobs"][0].update(started_at="2026-12-26T05:25:00-05:00")),
 ("started garbage but started valid",job(started_at="junk",started="2026-12-26T05:00:00-05:00"),lambda dd:dd["jobs"][0].update(status="done")),
 ("finished garbage but finished valid",job(finished_at="junk",finished="2026-12-26T05:30:00-05:00"),lambda dd:dd["jobs"][0].update(status="done")),
 ("est lowered in done edit actual10.5",job(finished_at="2026-12-26T05:10:30-05:00"),lambda dd:dd["jobs"][0].update(status="done",est_min=5)),
 ("duplicate done overrun appended",job(status="done"),lambda dd:dd["jobs"].append(job(status="done"))),
 ("status Done capital",job(),lambda dd:dd["jobs"][0].update(status="Done")),
]
for name,prev,mut in cases:
 ok,msg=attempt(prev,mut); print(name,"ACCEPT" if ok else "REFUSE",msg)
print("--- two-step ---")
for name,prev,mut in [
 ("running est->string edit",job(status="running"),lambda dd:dd["jobs"][0].update(est_min="ten")),
 ("running est removed",job(status="running"),lambda dd:dd["jobs"][0].pop("est_min")),
 ("code-done est->string",job(),lambda dd:dd["jobs"][0].update(est_min="ten")),
 ("running started moved later",job(status="running"),lambda dd:dd["jobs"][0].update(started_at="2026-12-26T05:25:00-05:00")),
]:
 ok,msg=attempt(prev,mut); print(name,"ACCEPT" if ok else "REFUSE",msg)
print("est_none_statuses",Counter(j.get("status") for j in d["jobs"] if jobsdb._est_value(j) is None))
claimed_status={"scheduled","held","running","code-done","done","superseded","waiting_blender_admission"}
outside=[j["id"] for j in d["jobs"] if j.get("status") not in claimed_status]
print("count_outside",len(outside),outside)
