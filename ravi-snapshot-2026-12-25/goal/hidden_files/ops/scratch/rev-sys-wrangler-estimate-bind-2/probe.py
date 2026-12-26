import sys, json
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/roles')
import drift_check
from render_wrangler import evaluate as EV
TOLD = drift_check.parse_t("2026-12-25T04:55"); T0=TOLD
rp = {"job":"RENDER-U1","done":100,"total":2748,"s_per_frame":6.0,"last_frame_t":T0,"unit":"U1","blend":"x.blend","finish":TOLD+25*60}
reg = {"jobs":[{"id":"RENDER-U1","unit":"U1","type":"build","status":"running"}]}
def est(**kw):
    p={"id":"E1","kind":"estimate","tracks":"render","status":"open","job":"RENDER-U1","told_finish":"2026-12-25T04:55"}; p.update(kw); return p
K="drift:E1@2026-12-25T04:55"; fails=[]
def chk(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ")+name, extra if not cond else "")
    if not cond: fails.append(name)
# streak resets
for nm, prev in [("10^9",10**9),("10^5000",10**5000),("neg",-1),("bool",True),("float",2.0),("str","9"),("None",None),("dict",{}),("10^6+1",10**6+1)]:
    a,u=EV(T0,True,rp,reg,{"items":[est()]},{"drift_streak":{K:prev}})
    chk(f"streak {nm} resets silent poll1", a=={} and u["drift_streak"]=={K:1}, f"{sorted(a)} {u['drift_streak']}")
for nm, prev in [("0",0),("1",1),("10^6",10**6)]:
    a,u=EV(T0,True,rp,reg,{"items":[est()]},{"drift_streak":{K:prev}})
    chk(f"streak prev {nm}", u["drift_streak"]=={K:prev+1} and (K in a)==(prev>=1), f"{sorted(a)}")
# state shapes
for nm, st in [("state list",[]),("state str","x"),("state None",None),("drift_streak str",{"drift_streak":"x"}),("drift_streak None",{"drift_streak":None})]:
    a,u=EV(T0,True,rp,reg,{"items":[est()]},st)
    chk(nm+" resets", a=={} and u["drift_streak"]=={K:1}, f"{sorted(a)}")
# containers named
for nm, pr in [("{}",{}),("items None",{"items":None}),("other keys",{"_doc":1}),("promises None",None),("promises list",[]),("promises int",42),("items dict",{"items":{}}),("items str",{"items":"x"})]:
    a,u=EV(T0,True,rp,reg,pr,{})
    chk(f"container {nm} named", "estimate:promises.json" in a, f"{sorted(a)}")
a,u=EV(T0,True,rp,reg,{"items":[]},{})
chk("items empty silent", a=={}, f"{sorted(a)}")
# duplicates: x3 one poll -> streak 1 silent; poll2 wakes streak2
a1,u1=EV(T0,True,rp,reg,{"items":[est(),est(),est()]},{})
a2,u2=EV(T0,True,rp,reg,{"items":[est(),est(),est()]},dict(u1,active=sorted(a1)))
chk("duplicate x3 once per poll", a1=={} and u1["drift_streak"]=={K:1} and K in a2 and u2["drift_streak"]=={K:2}, f"{sorted(a1)} {sorted(a2)} {u2['drift_streak']}")
# duplicate with different told = two estimates, both streak
a,u=EV(T0,True,rp,reg,{"items":[est(),est(id="E2")]},{})
chk("two distinct both streak1", len(u["drift_streak"])==2 and a=={}, f"{u['drift_streak']}")
# unnamed
a,u=EV(T0,True,rp,reg,{"items":[est(id=None,job=None)]},{})
chk("unnamed label", any("unnamed estimate" in k for k in a) and not any("None" in k for k in a), f"{sorted(a)}")
# slow/contention cap
for nm, st in [("slow 10^5000",{"streaks":{"slow":10**5000}}),("streaks str",{"streaks":"x"})]:
    a,u=EV(T0,True,dict(rp,level_shift="slow",recent_s_per_frame=120),reg,{"items":[]},st)
    chk(nm+" resets", not any(k.startswith("slow:") for k in a) and u["streaks"]=={"slow":1}, f"{sorted(a)} {u['streaks']}")
# live promises vs live target shape
prom=json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/promises.json'))
rp_live=dict(rp,job="RENDER-U2",finish=TOLD+105*60,odd_done=1364,even_done=0,total=2748,done=1364)
a,u=EV(T0,True,rp_live,reg,prom,{})
chk("live promises no crash, E-0155 silent", not any("E-0155" in k for k in a), f"{sorted(a)}")
print("live active:", sorted(a))
print("FAILS", fails)
sys.exit(1 if fails else 0)
