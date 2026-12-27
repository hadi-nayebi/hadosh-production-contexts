import copy, json, os, sys, tempfile
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import jobsdb
CP=dict(scope="single",boundary="in scope: probe; out of scope: rest",reference="r",known_bad="k",live_shape="l")
def job(**kw):
    j=dict(id="U3-REBIND-C01-BEAD",type="build",status="done",worker="p",kind="video",
           started_at="2026-12-26T05:58:04-05:00",finished_at="2026-12-26T06:35:26-05:00",
           est_min=15,claim_proof=copy.deepcopy(CP),
           code_done=dict(derived=[],derived_none="p",hostile=[],hostile_na="p"),hold="probe hold")
    j.update(kw); return j
prev=[job(), job(id="U3-REBIND-C03-BEAD",status="scheduled",est_min=30,finished_at=None,long_reason="one chunk rebind session, queues included")]
fd,path=tempfile.mkstemp(suffix=".json"); os.write(fd,json.dumps({"requests":[],"jobs":prev}).encode()); os.close(fd)
try:
    jobsdb.update(lambda d: [j.update(status="running") for j in d["jobs"] if j["id"].endswith("C03-BEAD")] and None, path=path)
    print("BEFORE: stale sibling C03 est30 launched after C01 actual 37.4 (2.5x est15): ACCEPTED (known-bad)")
except ValueError as e:
    print("BEFORE: refused:",e)
finally: os.unlink(path)
