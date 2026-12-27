#!/usr/bin/env python3
"""REV-U4-LABELS-AT-TIPS independent probe.
1 fill census/leaders/scale/ramp from fill+spec-copy+live.
2 labels AFTER judged vs (a) builder hybrid heads, (b) declared-kit tilt heads
  (REV-U4-C1-G11-FIX kit_pos: hub->tip tilt, tip_z=v3 head z fit, plan head_len, q).
3 plants: label shifted onto head; scale removed (cap)."""
import json, math, os, sys, collections
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT,"work/u4-labels-at-tips"))
sys.path.insert(0, os.path.join(ROOT,"kit"))
import labels_common as L
import arrow_layer as AL
NF=1962; BOATS=L.BOATS
fill=json.load(open(os.path.join(ROOT,"unit4-build/spec-rows-labels-tips-fill.json")))
print("entries",len(fill["entries"]),dict(collections.Counter(e["op"] for e in fill["entries"])))
rc=[e for e in fill["entries"] if e["op"]=="replace_channel"]
print("channels per boat/path",dict(collections.Counter((e["select"]["path"]) for e in rc)),
      "boats",len(set(e["select"]["owner"] for e in rc)))
# ramp structure: key frames + ipo per boat location x
for b in BOATS:
    e=[x for x in rc if x["select"]=={"owner":f"Word | {b}","path":"location","index":0}][0]
    ks=e["value"]["keys"]
    print("ramp",b,"keys",[k["co"][0] for k in ks],"ipo",sorted(set(k["ipo"] for k in ks)))
# leaders live vs copy
live=json.load(open(os.path.join(ROOT,"unit4-build/spec/leaders.json")))
copy=json.load(open(os.path.join(ROOT,"work/u4-labels-at-tips/spec-copy/leaders.json")))
print("leaders live items/more",len(live["items"]),len(live["more_items"]),
      "copy",len(copy["items"]),len(copy["more_items"]),
      "kept",[i.get("id") or i.get("name") for i in copy["items"]])
removed=[e["select"]["id"] for e in fill["entries"] if e["op"]=="remove_leaders_item"]
print("removed",len(removed),removed[:3],"...")
# scale/cap
design=json.load(open(os.path.join(ROOT,"work/u4-labels-at-tips/design.json")))
print("design keys",list(design)[:5])
der=fill["derived"]
for b in BOATS:
    print("scale",b,round(der[b]["scale"],3),"anchor",[round(x,3) for x in der[b]["anchor"]],
          "centre",[round(x,3) for x in der[b]["centre"]],"dist",der[b]["dist_px_f680"],"gap",der[b]["own_gap_px_f680"])

basis=L.Basis()
# drawn before f21 (ramp step hidden?)
for b in BOATS:
    d=basis.drawn(f"Rim | {b}")
    print("drawn",b,"f1-20",int(d[:20].sum()),"first",int(np.argmax(d))+1 if d.any() else None,
          "f526-613",int(d[525:613].sum()))
pts=basis.points()
def judge_all(off_scale):
    rows=[]
    for b in BOATS:
        off,s=off_scale(b)
        rect,centre,valid,speed=L.design_rect(basis,b,off,s)
        pairs=L.judge_rect(rect,valid,speed,pts)
        for pn,row in pairs.items():
            for cls,(g,f) in row.items(): rows.append((g,b,pn,cls,f))
    return rows
rows=judge_all(lambda b:(der[b]["off"],der[b]["scale"]))
for cls in ("settled","moving"):
    rs=sorted(r for r in rows if r[3]==cls)
    print("HYBRID worst",cls,[(round(r[0],1),r[1],r[2],r[4]) for r in rs[:5]],
          "failing",sum(1 for r in rs if r[0]<(8 if cls=="settled" else 0)))
# label-label settled stage f603, exit sweep
rects={}
for b in BOATS:
    rects[b]=L.design_rect(basis,b,der[b]["off"],der[b]["scale"])
def ll(f):
    out=[]
    for i,a in enumerate(BOATS):
        for c in BOATS[i+1:]:
            ra,rc_=rects[a][0][f-1],rects[c][0][f-1]
            dx=max(ra[0]-rc_[2],rc_[0]-ra[2]); dy=max(ra[1]-rc_[3],rc_[1]-ra[3])
            gap=math.hypot(max(dx,0),max(dy,0)) if max(dx,dy)>0 else max(dx,dy)
            out.append((round(gap,1),a,c))
    return sorted(out)[:3]
print("label-label f603",ll(603),"f680",ll(680),"f1501",ll(1501),"f1887",ll(1887))
# houseboat below
hb=rects["houseboat"][0][679]
heads_y=[basis.point_px(f"Head | {b}")[0][679][1] for b in BOATS]
print("houseboat rect680",np.round(hb,1),"max head y",round(max(heads_y),1))
# --- declared-kit tilt heads ---
spec=os.path.join(ROOT,"unit4-build/spec")
arrows=json.load(open(os.path.join(spec,"arrows.json")))
bmap={r["boat"]:r for r in json.load(open(os.path.join(spec,"boats_map.json")))["boats"]}
items={i["id"]:i for i in arrows["map_arrows"]["items"]}
PLAN={p["id"]:p for p in AL.plan_arrows(arrows,json.load(open(os.path.join(spec,"boats_map.json"))),[0.1,-0.58,0.1442])}
g11=json.load(open(os.path.join(ROOT,"unit4-build/spec-g11-fill.json")))
tipz={}
for e in g11["entries"]:
    if e.get("field")=="tip_z":
        ks=e["value"]["keys"]; tipz[e["select"]["id"]]=np.interp(np.arange(1,NF+1),[k[0] for k in ks],[k[1] for k in ks])
print("tip_z boats",len(tipz))
tilt_pts=[]
for b in BOATS:
    hub=basis.world(f"Vector | {b}")[:,:,:3] if False else basis.world(f"Vector | {b}")[:,:,3]
    gen=basis.world(f"Head | {b}")[:,:,3].copy()  # XY GEN, z v3 (hybrid)
    ang=math.radians(bmap[b]["angle_deg"]); length=items[b]["length"]; hl=PLAN[b]["head_len"]
    dirxy=np.array([math.cos(ang),math.sin(ang)])
    tip=np.zeros((NF,3)); tip[:,0]=hub[:,0]+dirxy[0]*length; tip[:,1]=hub[:,1]+dirxy[1]*length; tip[:,2]=tipz[b]
    v=tip-hub; Ln=np.linalg.norm(v,axis=1)
    rel=gen-hub; q=np.clip((rel[:,0]*dirxy[0]+rel[:,1]*dirxy[1])/(length-hl),0,1.5)
    pos=hub+(q*(Ln-hl))[:,None]*(v/Ln[:,None])
    px,valid=L.project(basis.cam,basis.lens,basis.sensor,pos)
    tilt_pts.append((b,"Head",f"Head | {b}",px,valid & basis.drawn(f"Head | {b}")))
    if b in ("houseboat","speedboat","longship","galleon"):
        print("tilt f613",b,"head",np.round(pos[612],3),"hybrid",np.round(gen[612],3),
              "tip",np.round(tip[612],3),"anchor_used",der[b]["anchor"])
    # pin points unchanged
    pin=[p for p in pts if p[2]==f"Map pin | {b}"][0]; tilt_pts.append(pin)
rows2=[]
for b in BOATS:
    rect,centre,valid,speed=rects[b]
    pairs=L.judge_rect(rect,valid,speed,tilt_pts)
    for pn,row in pairs.items():
        for cls,(g,f) in row.items(): rows2.append((g,b,pn,cls,f))
for cls in ("settled","moving"):
    rs=sorted(r for r in rows2 if r[3]==cls)
    print("TILT worst",cls,[(round(r[0],1),r[1],r[2],r[4]) for r in rs[:6]],
          "failing",sum(1 for r in rs if r[0]<(8 if cls=="settled" else 0)))
# anchor vs actual tilt tip at f680 (label-at-tip claim under tilt)
for b in BOATS:
    hub=basis.world(f"Vector | {b}")[679,:,3]
    ang=math.radians(bmap[b]["angle_deg"]); length=items[b]["length"]
    tip=np.array([hub[0]+math.cos(ang)*length,hub[1]+math.sin(ang)*length,tipz[b][679]])
    print("anchor-vs-tilt-tip680",b,"dxy",round(float(np.linalg.norm(tip[:2]-np.array(der[b]['anchor'][:2]))),3),
          "dz",round(float(tip[2]-der[b]['anchor'][2]),3))
# plants
rows3=judge_all(lambda b:((np.array(der["cutter"]["off"])+np.array([0,0,0])).tolist() if b=="houseboat" else der[b]["off"],der[b]["scale"]))
print("PLANT houseboat-at-cutter-offset worst settled",[(round(r[0],1),r[1],r[2],r[4]) for r in sorted([r for r in rows3 if r[3]=='settled'])[:3]])
print("cap check: front cap 19.03; unscaled cap = 19.03/scale:",
      {b:round(19.03/der[b]["scale"],1) for b in BOATS})
print("PROBE DONE")
