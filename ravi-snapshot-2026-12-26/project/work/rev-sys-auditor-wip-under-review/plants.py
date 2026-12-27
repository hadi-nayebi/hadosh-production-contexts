import sys
sys.path.insert(0, "/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops")
import focus as F, constraint_panel as CP
def reg(jobs): return {"focus":{"unit":"U1"},"jobs":jobs}
def cd(i): return {"id":i,"type":"build","unit":"U1","status":"code-done","started_at":"2026-12-26T05:00:00-05:00"}
def rv(i,**kw):
    d={"id":i,"type":"review","unit":"U1","status":"running","started_at":"2026-12-26T05:00:00-05:00"}; d.update(kw); return d
fails=[]
def chk(name,cond,extra=""):
    print(("PASS " if cond else "FAIL ")+name,extra)
    if not cond: fails.append(name)
# boundary: exactly cap awaiting + many under -> no >cap finding, gate binds
st=F.wip_stages(reg([cd(f"U1-A{k}") for k in range(3)]+[cd(f"U1-U{k}") for k in range(5)]+[rv("REV-U",reviews=[f"U1-U{k}" for k in range(5)])]))
chk("boundary 3 awaiting/5 under counts",len(st["awaiting_review"])==3 and len(st["under_review"])==5,str(st))
chk("gate binds at exactly 3 awaiting",F.review_gate_binds(3) is True and F.review_gate_binds(2) is False)
# padded list entry (no live shape: census 0 padded)
st=F.wip_stages(reg([cd("U1-A"),rv("REV-X",reviews=[" U1-A "])]))
chk("padded list entry does NOT cover (archive candidate)",st["awaiting_review"]==["U1-A"] and st["under_review"]==[],str(st))
# empty declaration falls back to REV-; blank comma string does not
st=F.wip_stages(reg([cd("U1-A"),rv("REV-U1-A",reviews=[])]))
chk("reviews=[] REV- fallback covers",st["under_review"]==["U1-A"])
st=F.wip_stages(reg([cd("U1-A"),rv("REV-U1-A",reviews=" , ")]))
chk("reviews=' , ' no fallback, awaiting",st["awaiting_review"]==["U1-A"])
# self-coverage excluded; lowercase rev- id
st=F.wip_stages(reg([cd("U1-A"),rv("REV-U1-A",reviews=["REV-U1-A"])]))
chk("self-review does not cover target",st["awaiting_review"]==["U1-A"])
st=F.wip_stages(reg([cd("U1-A"),rv("rev-U1-A")]))
chk("lowercase rev- prefix covers",st["under_review"]==["U1-A"])
# composite type build+review running naming reviews covers (no live shape)
st=F.wip_stages(reg([cd("U1-A"),rv("U1-Z",type="build+review",reviews=["U1-A"])]))
chk("composite build+review covers (archive candidate)",st["under_review"]==["U1-A"],str(st))
# stages({}) / stages(None) now None (was zero counts pre-change)
chk("constraint stages empty reg -> None",CP.stages({}) is None and CP.stages(None) is None)
# awaiting_review_count malformed -> None, never 0
chk("awaiting count malformed -> None",F.awaiting_review_count({"jobs":[42]}) is None)
print("ALL PASS" if not fails else f"FAILURES {fails}")
sys.exit(1 if fails else 0)
