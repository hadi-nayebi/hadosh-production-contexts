import json, os, sys, time
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import claim_dims as cd, focus
SCR = os.path.join(OPS, "scratch/rev-claim-gate")
reg = json.load(open(os.path.join(OPS, "jobs.json")))
CP = {"scope":"class","boundary":"x out of scope y","reference":"r"*20,
      "known_bad":"k"*20,"live_shape":"l"*20,
      "enumeration":"mechanical enumeration test"}
def job(manifest, **kw):
    p = os.path.join(SCR, "manifest.json")
    json.dump(manifest, open(p,"w"))
    j = {"id":"PROBE","type":"build","kind":"system","request":"H132",
         "status":"running","started_at":"2026-12-25T18:00:00-05:00",
         "claim_proof":dict(CP, dimensions=p)}
    j.update(kw); return j
def probs(manifest, **kw):
    j = job(manifest, **kw)
    return focus.claim_proof_problems(j, reg)

# scratch fixtures
open(os.path.join(SCR,"trivial.md"),"w").write("hello world\nnothing here\n")
open(os.path.join(SCR,"test_probe.py"),"w").write("# e x z q\nCASE='live literal'\n")
open(os.path.join(SCR,"reader.py"),"w").write(
    "def f(j):\n"
    "    a = j['status']\n"                 # canonical read
    "    b = getattr(j, 'kind', None)\n"    # getattr spelling
    "    c = 'unit' in j\n"                 # in-check
    "    d = j.pop('request', None)\n"       # pop
    "    e = j.setdefault('worker', None)\n"
    "    j['finished_at'] = 1\n"            # store, not read
    "    return a,b,c,d,e\n")
open(os.path.join(SCR,"writer.py"),"w").write(
    "import bpy\ndef g(spec):\n"
    "    open('out.json','w').write('{}')\n"
    "    x = spec['libraries']\n    return x\n")
json.dump({"libraries":[],"files":[],"scripts":[]},
          open(os.path.join(SCR,"depcensus.json"),"w"))
open(os.path.join(SCR,"census.txt"),"w").write("anything\n")

print("A trivial manifest (md, no labels, no characteristics):",
      probs({"files_under_test":[SCR+"/trivial.md"],"tests":[SCR+"/test_probe.py"],
             "characteristics":[]}))
ids,_ = cd.required_items({"files_under_test":[OPS+"/drift_check.py"],
                           "tests":[SCR+"/test_probe.py"]}, reg)
print("B drift_check whole-file derived items:", len(ids))
import ast
tree = ast.parse(open(OPS+"/drift_check.py").read())
fns = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
small = min(fns, key=lambda fn: len(cd.required_items(
    {"files_under_test":[OPS+"/drift_check.py"],
     "functions_under_test":[OPS+"/drift_check.py::"+fn],
     "tests":[SCR+"/test_probe.py"]}, reg)[0]))
ids2,_ = cd.required_items({"files_under_test":[OPS+"/drift_check.py"],
    "functions_under_test":[OPS+"/drift_check.py::"+small],
    "tests":[SCR+"/test_probe.py"]}, reg)
print("B narrowed to", small, "derived items:", len(ids2), ids2[:5])

m = {"files_under_test":[SCR+"/reader.py"],"tests":[SCR+"/test_probe.py"]}
ids3,_ = cd.required_items(m, reg)
print("E reader.py derived:", sorted(ids3))
# C: NA everything; D: single-char case ids for everything
na = [dict(id=i, reason="not applicable because reasons") for i in ids3
      if not i.startswith("census:")]
print("C NA-all:", probs(dict(m, characteristics=[], not_applicable=na)))
chars = []
for i in ids3:
    parts = cd.derive(m, reg, [])[0][i]
    parts = parts[0] if parts and isinstance(parts[0], tuple) else parts
    chars.append({"id":i,"cases":{p:["e"] for p in parts}})
print("D one-char case id 'e' everywhere:",
      [p for p in probs(dict(m, characteristics=chars)) if "live value" not in p])

mw = {"files_under_test":[SCR+"/writer.py"],"tests":[SCR+"/test_probe.py"],
      "dependency_census":SCR+"/depcensus.json",
      "census":[{"kind":"media","output":SCR+"/census.txt"}]}
idsw,_ = cd.required_items(mw, reg)
print("F/G writer derived:", sorted(idsw))
charsw = []
for i in idsw:
    if i in ("dependency_census",) or i.startswith("census:"): continue
    parts = cd.derive(mw, reg, [])[0][i]
    parts = parts[0] if parts and isinstance(parts[0], tuple) else parts
    charsw.append({"id":i,"cases":{p:["e"] for p in parts}})
print("F empty dep-census + G any-file census:", probs(dict(mw, characteristics=charsw)))

print("H live_values final_queue (bool):", cd.live_values(reg, "final_queue"),
      "| render_kind:", cd.live_values(reg, "render_kind"))
for t,kind in [("ops","system"),("ops","video"),("research","system"),
               ("build+review","system"),(["build"],"system"),(" Build ","system"),
               ("build","video")]:
    j = {"id":"P","type":t,"kind":kind,"request":"H132","status":"running",
         "started_at":"2026-12-25T18:00:00-05:00","claim_proof":dict(CP)}
    print("I type",t,"kind",kind,"->",focus.claim_proof_problems(j,reg))
for st in ["2026-12-25T17:44:59-05:00","2026-12-25T17:45:00-05:00",
           "2026-12-25T17:45:01-05:00", 1798236300, "2026-12-25T17:00:00",
           "garbage", None, True]:
    print("J started_at",st,"grandfathered",cd.grandfathered({"started_at":st}))
# K validate cost with a G2 prefix
open(os.path.join(SCR,"labelled.md"),"w").write("RENDER POLICY: draft only\n")
mk = {"files_under_test":[SCR+"/labelled.md"],"tests":[SCR+"/test_probe.py"],
      "characteristics":[]}
t0=time.time(); ids_k,pr_k = cd.required_items(mk, reg)
print("K G2 derive %.2fs items %d problems %s" % (time.time()-t0,len(ids_k),pr_k[:2]))
t0=time.time(); cd.required_items(mk, reg)
print("K G2 derive again (cached text) %.2fs" % (time.time()-t0))

# D2/F2/G2 variants: distinct 1-char ids per partition; fresh census
chars2 = []
for i in ids3:
    parts = cd.derive(m, reg, [])[0][i]
    parts = parts[0] if parts and isinstance(parts[0], tuple) else parts
    chars2.append({"id":i,"cases":{p:[c] for p,c in zip(parts,"exzq")}})
# live literals must appear in tests: add them
open(os.path.join(SCR,"test_probe.py"),"a").write(
    "\n'code-done' 'done' 'held' 'running' 'scheduled' 'superseded' 'waiting_blender_admission'\n")
print("D2 1-char ids e/x/z per partition:", probs(dict(m, characteristics=chars2)))
charsw2 = []
for i in idsw:
    if i == "dependency_census" or i.startswith("census:"): continue
    parts = cd.derive(mw, reg, [])[0][i]
    parts = parts[0] if parts and isinstance(parts[0], tuple) else parts
    charsw2.append({"id":i,"cases":{p:[c] for p,c in zip(parts,"exzq")}})
print("F2 empty dep-census, G2 census fresh vs earlier start:",
      probs(dict(mw, characteristics=charsw2),
            started_at="2026-12-25T17:00:00-05:00"))
