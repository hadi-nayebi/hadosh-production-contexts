"""Camera collision check (round 19): the camera must never be inside a building or have a building within 25 m in front of it.
  python3 tools/qa/collision_check.py units/world.json T0 T1   (boxes from /home/claude/q4/r14/boxes.json, the lots both the engine and Blender build)
Found in the round 19 full render: the camera flew through a block at 63-66 s; this check now runs on the whole path before any render."""
import json,sys,math
sys.path.insert(0,'/home/claude/q4/wt/tools/author'); import camsim
B=json.load(open('/home/claude/q4/r14/boxes.json'))
W=json.load(open(sys.argv[1])); t0,t1=float(sys.argv[2]),float(sys.argv[3])
hero=W['city'].get('hero',[])
boxes=[(b[0],b[1],b[2],b[3],b[4]) for b in B]+[(h['x'],h['z'],h['w'],h['d'],h['h']) for h in hero]
def inside(p,m=2.0):
    for x,z,w,d,h in boxes:
        if abs(p[0]-x)<w/2+m and abs(p[2]-z)<d/2+m and p[1]<h+m: return (x,z,w,d,h)
    return None
P,G,_=camsim.camera(W); bad=[]
t=t0
while t<t1:
    p=P(t); g=G(t); hit=inside(p)
    # near occlusion: points along view ray within 25 m
    occ=None
    v=[g[i]-p[i] for i in range(3)]; L=math.hypot(*v); u=[x/L for x in v]
    for s in (3,6,10,15,20,25):
        q=[p[i]+u[i]*s for i in range(3)]
        if s<L and inside(q,0.0): occ=s; break
    if hit or occ: bad.append((round(t,2), 'inside' if hit else 'ray blocked at %dm'%occ, [round(x) for x in p]))
    t+=0.1
print(len(bad)); [print(b) for b in bad[:40]]
