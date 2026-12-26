import json, sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import drift_check as D

def ctx(jobs): return {"reg": {"jobs": jobs}}
def J(i, status="done", type="build", deps=None, **kw):
    j = {"id": i, "status": status, "type": type}
    if deps is not None: j["depends_on"] = deps
    j.update(kw); return j
def run(jobs): return D.r_render_deps(ctx(jobs))
fails = []
def want(name, jobs, n):
    got = run(jobs)
    ok = len(got) == n
    print(f"{'PASS' if ok else 'FAIL'} {name}: {len(got)} findings want {n} {[g['evidence'] for g in got]}")
    if not ok: fails.append(name)

gate = J("GATE-U2-PRERENDER", "done", "ops")
# reference: render -> done gate, parallel review running not a dep
want("reference", [J("RENDER-U2","running","build",["GATE-U2-PRERENDER"]), gate,
                   J("REV-U2-COMPARE-3","running","review")], 0)
# live pre-fix shape
want("pre-fix", [J("RENDER-U2","running","build",["REV-U2-COMPARE-3","U2-AUDIO"]),
                 J("REV-U2-COMPARE-3","running","review"), J("U2-AUDIO","done","build"),
                 J("GATE-U2-PRERENDER","done","ops",["REV-U2-COMPARE-3"])], 2)
# round-1 known-bads: render spellings escaping
for rid in ("U3-render","RU3-render","U6-render","RENDER-U3","RENDER-S1-U1"):
    want(f"render-spelling {rid}", [J(rid,"running","build",["REV-X"]), J("REV-X","running","review")], 1)
# not-render spellings not judged even with review dep
for rid in ("RENDER-STATE-EVAL","RENDER-RECOVER-DEAD","SYS-RENDER-ADMISSION-DEPS","U1-HIDE-RENDER","U2-RENDER-ROUTE"):
    want(f"not-render {rid}", [J(rid,"running","build",["REV-X"]), J("REV-X","running","review")], 0)
# gate spellings accepted as sole dep
for gid, gt in (("GATE-U2-PRERENDER","ops"),("GATE-U2-GEN-3","build"),("U2-GEN-EVALDUMP","build"),("GATE-U3","build")):
    want(f"gate {gid}", [J("RENDER-U2","scheduled","build",[gid]), J(gid,"done",gt)], 0)
# not-gate check-code as sole dep flagged
for gid, gt in (("SYS-VIDEO-CLAIM-GATE-2","build"),("SYS-REWORK-GATE-2","build"),
                ("GATE-harden","build"),("U2-INVESTIGATE","build"),
                ("GATE-X","build+review"),("GATE-U2-GEN","review"),("GATE-U2-GEN","frobnicate"),("GATE-U2-GEN",None)):
    want(f"not-gate {gid}/{gt}", [J("RENDER-U2","running","build",[gid]), J(gid,"done",gt)], 1)
# marker adds, never removes; unrecognised adds nothing
want("marker render odd id", [J("ODD-JOB","running","build",["REV-X"],admission_role="render"), J("REV-X","running","review")], 1)
want("marker film_gate odd id", [J("RENDER-U2","running","build",["ODD-GATE"]), J("ODD-GATE","done","build",admission_role="film_gate")], 0)
want("marker cannot remove grammar", [J("RENDER-U2","running","build",["REV-X"],admission_role="neither"), J("REV-X","running","review")], 1)
want("unrecognised marker adds nothing", [J("ODD-JOB","running","build",["REV-X"],admission_role="banana"), J("REV-X","running","review")], 0)
want("marker film_gate but review type", [J("RENDER-U2","running","build",["ODD-GATE"]), J("ODD-GATE","done","build+review",admission_role="film_gate")], 1)
# dep status sweep: gate dep any status = clean (declared boundary); review dep any status flagged
for ds in ("scheduled","running","code-done","done","held","superseded","waiting_blender_admission"):
    want(f"gate dep status {ds}", [J("RENDER-U2","scheduled","build",["GATE-U2-PRERENDER"]), J("GATE-U2-PRERENDER",ds,"ops")], 0)
    want(f"review dep status {ds}", [J("RENDER-U2","scheduled","build",["GATE-U2-PRERENDER","REV-X"]), gate, J("REV-X",ds,"review")], 1)
# render status sweep
for rs, n in (("scheduled",1),("waiting_blender_admission",1),("running",1),("code-done",1),("done",0),("superseded",0),("held",0)):
    want(f"render status {rs}", [J("RENDER-U2",rs,"build",["REV-X"]), J("REV-X","running","review")], n)
# done gate unmet / self / missing; done gate deps done+superseded clean
want("done gate unmet", [J("GATE-U2-PRERENDER","done","ops",["X"]), J("X","running","build")], 1)
want("done gate self-dep", [J("GATE-U2-PRERENDER","done","ops",["GATE-U2-PRERENDER"])], 1)
want("done gate missing dep", [J("GATE-U2-PRERENDER","done","ops",["NOPE"])], 1)
want("done gate deps ok", [J("GATE-U2-PRERENDER","done","ops",["X","Y"]), J("X","done","build"), J("Y","superseded","build")], 0)
# malformed shapes fail by name, never crash
for name, jobs, n in [
    ("deps int", [J("RENDER-U2","running","build",5)], 1),
    ("deps list w/ int", [J("RENDER-U2","running","build",["GATE-U2-PRERENDER",5]), gate], 1),
    ("deps string", [J("RENDER-U2","running","build","GATE-U2-PRERENDER"), gate], 0),
    ("no deps", [J("RENDER-U2","running","build")], 1),
    ("jobs not list", None, 1),
]:
    try:
        got = D.r_render_deps({"reg":{"jobs":"nope"}}) if jobs is None else run(jobs)
        ok = len(got) == n
        print(f"{'PASS' if ok else 'FAIL'} malformed {name}: {len(got)} want {n}")
        if not ok: fails.append(name)
    except Exception as e:
        print(f"FAIL malformed {name}: raised {e!r}"); fails.append(name)
# live register: rule clean; classify every live RENDER/GATE/EVALDUMP/PROOF id
reg = json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))
live = D.r_render_deps({"reg": reg})
print(f"live register RENDERDEPS findings: {len(live)} {[g['evidence'] for g in live]}")
if live: fails.append("live")
roles = {}
for j in reg["jobs"]:
    i = j.get("id","")
    if any(k in i.upper() for k in ("RENDER","GATE","EVALDUMP","PROOF")):
        roles.setdefault(D._admission_role(j), []).append(i)
for r in sorted(roles): print(f"live {r}: {sorted(roles[r])}")
print("PROBE", "ALL PASS" if not fails else f"FAILURES {fails}")
