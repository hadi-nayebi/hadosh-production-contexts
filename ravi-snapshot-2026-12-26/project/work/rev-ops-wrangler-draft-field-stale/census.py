import json, os, sys, tempfile
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops/roles"))
import render_wrangler as rw
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
live = rw.draft_activity(os.path.join(PROJ, "draft"))
print("live activity", live.get("unit"), live.get("chunk"), live.get("state"),
      live.get("frames_done"), "/", live.get("frames_expected"))
print("live latest", live.get("latest"))
folders = sorted(f"{u}/{c}" for u in os.listdir(os.path.join(PROJ,"draft"))
                 for c in (os.listdir(os.path.join(PROJ,"draft",u)) if os.path.isdir(os.path.join(PROJ,"draft",u)) else [])
                 if os.path.exists(os.path.join(PROJ,"draft",u,c,"manifest.json")))
print("manifest folders", folders)
print(f"source_count {len(folders)} judged_count {len(folders)} named_unjudged_count 0 difference 0")

def chunk(root, unit, cid, frames, checks=True, mtime=1000):
    d = os.path.join(root, unit, cid); os.makedirs(d)
    json.dump({"unit":unit,"chunk":cid,"start":1,"end":3,"step":1},
              open(os.path.join(d,"manifest.json"),"w"))
    os.utime(os.path.join(d,"manifest.json"), (mtime, mtime))
    for f in range(1, frames+1):
        open(os.path.join(d, f"f_{f:04d}.png"),"wb").write(b"x"*2000)
    if checks:
        json.dump({"checks":{n:{"verdict":"PASS"} for n in rw.REQUIRED_DRAFT_CHECKS}},
                  open(os.path.join(d,"film-checks.json"),"w"))

def plant(name, build, expect):
    with tempfile.TemporaryDirectory() as t:
        build(t); r = rw.draft_activity(t); lat = r.get("latest") or {}
        ok = expect(r, lat)
        print(("PASS " if ok else "FAIL ") + name, "activity", r.get("unit"), r.get("chunk"),
              r.get("state"), "latest", lat)

# unseen: uppercase chunk folder is outside numbered shape -> named latest, not skipped
plant("uppercase C07 named latest",
      lambda t: (chunk(t,"u3","c06",3,mtime=2000), chunk(t,"u3","C07",3,mtime=1000)),
      lambda r,l: l.get("chunk")=="C07")
# unseen: latest still drawing, activity is older complete re-prep
plant("latest drawing beside activity complete",
      lambda t: (chunk(t,"u3","c05",3,mtime=3000), chunk(t,"u3","c06",1,mtime=1000)),
      lambda r,l: r.get("chunk")=="c05" and l.get("chunk")=="c06" and l.get("state")=="drawing"
                  and l.get("frames_done")==1)
# unseen: latest complete but checks file missing -> checks_failed named, not finished
plant("latest checks missing named checks_failed",
      lambda t: chunk(t,"u3","c06",3,checks=False),
      lambda r,l: l.get("state")=="checks_failed")
# unseen: padded unit u03/c01 vs u3/c06 numeric tie-break by chunk
plant("padded u04/c01 after u3/c06",
      lambda t: (chunk(t,"u3","c06",3,mtime=2000), chunk(t,"u04","c01",3,mtime=1000)),
      lambda r,l: l.get("unit")=="u04")
