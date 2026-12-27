import copy, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
tmp = tempfile.mkdtemp(dir=PROJ + "/work/rev-sys-prose-count-drift")
rel = os.path.relpath(tmp, PROJ)
readme = os.path.join(rel, "README.md"); log = os.path.join(rel, "run.log")
open(os.path.join(tmp, "README.md"), "w").write("all other 48 rows, 7 dropped\n")
open(os.path.join(tmp, "run.log"), "w").write("rows 48 dropped 7\n")
def job(status="running", jtype="build", **kw):
    j = {"id": "PLANT", "type": jtype, "status": status,
         "started_at": "2026-12-26T09:00:00-05:00", "kind": "system"}
    j.update(kw); return j
def attempt(prev, after):
    return jobsdb.prose_count_problems(prev, {"jobs": after})
BOUND = {"files": [{"path": readme, "cwd": "PROJ", "logs": [log], "exempt": []}]}
SELF = {"files": [{"path": readme, "cwd": "PROJ", "logs": [readme], "exempt": []}]}
SELF2 = {"files": [{"path": readme, "cwd": "PROJ", "logs": ["./" + readme], "exempt": []}]}
NONE = {"claim": "none", "reason": "no prose"}
cases = [
 ("self-log binds own tokens", attempt([job()], [job("code-done", prose_count_evidence=SELF)])),
 ("self-log ./ spelling", attempt([job()], [job("code-done", prose_count_evidence=SELF2)])),
 ("files->none weakening after entry", attempt([job("code-done", prose_count_evidence=BOUND)], [job("code-done", prose_count_evidence=NONE)])),
 ("none->files strengthening", attempt([job("code-done", prose_count_evidence=NONE)], [job("code-done", prose_count_evidence=BOUND)])),
 ("born code-done absent record", attempt([], [job("code-done")])),
 ("research+build composite absent", attempt([job(jtype="research+build")], [job("code-done", jtype="research+build")])),
 ("retype research->review entering absent", attempt([job(jtype="research")], [job("code-done", jtype="review")])),
 ("claim None capital", attempt([job()], [job("code-done", prose_count_evidence={"claim": "None", "reason": "x"})])),
 ("claim padded none", attempt([job()], [job("code-done", prose_count_evidence={"claim": " none ", "reason": "x"})])),
 ("duplicate file entries unbound", attempt([job()], [job("code-done", prose_count_evidence={"files": BOUND["files"] * 2})])),
 ("bound control (48 unbound)", attempt([job()], [job("code-done", prose_count_evidence=BOUND)])),
]
for name, probs in cases:
    print(name, "->", "REFUSED" if probs else "ACCEPTED", probs[:1])
