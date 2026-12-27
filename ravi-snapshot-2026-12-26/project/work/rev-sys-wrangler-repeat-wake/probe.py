#!/usr/bin/env python3
"""Reviewer plants for SYS-WRANGLER-REPEAT-WAKE. Run from OPS."""
import json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS); sys.path.insert(0, os.path.join(OPS, "roles"))
import render_wrangler as RW
NOW = 1798270560.0
fails = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" :: {detail}"))
    if not cond: fails.append(name)

def chunk(root, cid="c03", start=1303, end=2188, sha="a"*64, mtime=NOW-600, checks="PASS"):
    d = os.path.join(root, "u3", cid); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "manifest.json")
    json.dump({"unit":"u3","chunk":cid,"start":start,"end":end,"percent":40,
               "step":3,"samples":1,"blend":"/x/b.blend","blend_sha256":sha,
               "inputs":[]}, open(p,"w"))
    os.utime(p,(mtime,mtime))
    for f in RW._draft_grid(start,end,3):
        fp=os.path.join(d,f"f_{f:04d}.png")
        if not os.path.exists(fp): open(fp,"wb").write(b"\x89PNG"+b"x"*2000)
        os.utime(fp,(NOW-180,NOW-180))
    rec={n:{"verdict":checks} for n in RW.REQUIRED_DRAFT_CHECKS}
    json.dump({"unit":"u3","chunk":cid,"checks":rec},open(os.path.join(d,"film-checks.json"),"w"))
    return p

RP={"done":1374,"total":2748,"unit":"U2","job":"RENDER-U2",
    "blend":"unit2-build/Picture-02-GEN.blend","s_per_frame":7.3,"last_frame_t":NOW-40000}
REG={"focus":{"allowed_units":["U3"]},"deliverables":{"locked_units":["U1","U2"]},
     "jobs":[{"id":"RENDER-U2","unit":"U2","status":"held","type":"build",
              "render_kind":"final","final_queue":True,"hold":"queued"}]}
def poll(root,live,state,reg=REG):
    active,upd=RW.evaluate(NOW,live,RP,reg,{"items":[]},state,
                           {"cmdlines":[],"draft":RW.draft_activity(root)})
    prev=state.get("active",[]) if isinstance(state.get("active",[]),list) else []
    new=sorted(set(active)-set(prev))
    return new,active,upd,dict(state,active=sorted(active),**upd)
def fin(new): return [k for k in new if k.startswith("draft_finished")]

# 1 finished while LIVE first: no wake, not remembered; idle wakes once; live/idle no repeat
with tempfile.TemporaryDirectory() as root:
    chunk(root); state={}
    new,_,upd,state=poll(root,True,state)
    check("finished while live: no wake, not yet remembered",
          not fin(new) and state.get("draft_finished_woken")==[], f"{new} {state.get('draft_finished_woken')}")
    new,_,upd,state=poll(root,False,state)
    check("then idle wakes once", len(fin(new))==1, str(new))
    wakes=[]
    for live in (True,False,False):
        new,_,upd,state=poll(root,live,state); wakes+=fin(new)
    check("live interval after wake: no repeat", wakes==[], str(wakes))
    check("routine summary already_woken", upd["draft"].get("already_woken") is True, str(upd["draft"]))
    # 2 touch only (mtime +3600, same bytes): no new wake
    p=os.path.join(root,"u3","c03","manifest.json"); os.utime(p,(NOW+3000,NOW+3000))
    new,_,upd,state=poll(root,False,state)
    check("touch-only manifest (same bytes) does not re-wake", not fin(new), str(new))
    # 3 redraw same mtime second as original, new bytes: wakes again once
    chunk(root,sha="c"*64,mtime=NOW-600)
    new,_,upd,state=poll(root,False,state)
    check("redraw new bytes same mtime wakes again", len(fin(new))==1, str(new))
    new,_,upd,state=poll(root,True,state); new,_,upd,state=poll(root,False,state)
    check("redraw wakes only once across live", not fin(new), str(new))

# 4 malformed remembered state shapes
with tempfile.TemporaryDirectory() as root:
    chunk(root)
    for bad in ("u3/c03@x", {"u3/c03@x":1}, [42,None,["x"],True], 42, None, True):
        try:
            new,_,upd,st=poll(root,False,{"draft_finished_woken":bad})
            ok=len(fin(new))==1
        except Exception as e:
            ok=False; new=f"CRASH {type(e).__name__} {e}"
        check(f"malformed woken {type(bad).__name__} wakes once no crash", ok, str(new))
    # woken list with duplicates + other chunk preserved, current suppressed
    da=RW.draft_activity(root); tag=f"u3/c03@{da['manifest_sha256']}"
    new,_,upd,st=poll(root,False,{"draft_finished_woken":[tag,tag,"u3/c02@old"]})
    check("exact tag suppresses; dupes deduped, other kept",
          not fin(new) and st["draft_finished_woken"]==[tag,"u3/c02@old"], f"{new} {st['draft_finished_woken']}")
    # near-miss tag (truncated sha) must NOT suppress
    new,_,upd,st=poll(root,False,{"draft_finished_woken":[tag[:-1]]})
    check("truncated-sha tag does not suppress", len(fin(new))==1, str(new))

# 5 legacy adoption while live, then idle: no wake ever
with tempfile.TemporaryDirectory() as root:
    chunk(root)
    legacy={"active":[f"draft_finished:u3/c03@{int(NOW-600)}"]}
    new,_,upd,state=poll(root,True,legacy)
    new2,_,upd,state=poll(root,False,state)
    check("legacy adopted while live, idle after does not wake",
          not fin(new) and not fin(new2) and len(state["draft_finished_woken"])==1,
          f"{new} {new2} {state.get('draft_finished_woken')}")
    # stale legacy (older mtime) does not suppress
    new,_,upd,st=poll(root,False,{"active":[f"draft_finished:u3/c03@{int(NOW-7200)}"]})
    check("stale legacy does not suppress", len(fin(new))==1, str(new))
    # malformed legacy active shapes
    for bad in ({"draft_finished:x":1}, "draft_finished:u3/c03@"+str(int(NOW-600)), 42, None):
        try:
            new,_,upd,st=poll(root,False,{"active":bad})
            ok=True; detail=str(new)
        except Exception as e:
            ok=False; detail=f"CRASH {type(e).__name__} {e}"
        check(f"malformed active {type(bad).__name__} no crash", ok, detail)

# 6 checks FAIL first, then PASS same manifest: finished wakes once
with tempfile.TemporaryDirectory() as root:
    chunk(root,checks="FAIL"); state={}
    new,_,upd,state=poll(root,False,state)
    check("checks-failed wakes as checks_failed not finished",
          any(k.startswith("draft_checks_failed") for k in new) and not fin(new), str(new))
    chunk(root,checks="PASS")
    new,_,upd,state=poll(root,False,state)
    check("checks then PASS same manifest wakes finished", len(fin(new))==1, str(new))

# 7 idle order: ready Blender job named; none ready named not-a-fault
with tempfile.TemporaryDirectory() as root:
    chunk(root)
    reg=dict(REG,jobs=REG["jobs"]+[{"id":"U3-GEN-C6","unit":"U3",
             "status":"waiting_blender_admission","type":"build"}])
    new,active,upd,st=poll(root,False,{},reg=reg)
    text=" ".join(active.values())
    check("order names ready Blender job", "U3-GEN-C6" in text, text[:300])
    new,active,upd,st=poll(root,False,{})
    text=" ".join(active.values())
    check("no ready job: idle slot named not a fault",
          "no ready Blender job waits" in text, text[:300])

print("FAILURES", fails if fails else "none")
sys.exit(1 if fails else 0)
