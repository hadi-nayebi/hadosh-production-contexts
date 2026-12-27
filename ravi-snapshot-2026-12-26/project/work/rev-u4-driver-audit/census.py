import json, re, sys
sys.path.insert(0, "/tmp/revdrv")
import audit
PROJ="/home/hatch/workspace/projects/section-zero-blender"
d=json.load(open(PROJ+"/unit4-build/dump/dump-v3.json"))
# every anim dict anywhere in dump: keys census
keysets={}
def walk(o):
    if isinstance(o,dict):
        if isinstance(o.get("anim"),dict) and o["anim"]:
            k=tuple(sorted(o["anim"])); keysets[k]=keysets.get(k,0)+1
        for k,v in o.items():
            if k!="anim": walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(d)
print("anim_keysets",keysets)
print("drivers_or_nla_keys_anywhere",sum(v for k,v in keysets.items() if "drivers" in k or "nla" in k))
print("actions",len(d["actions"]),"dup_names",len(d["actions"])-len({a[0] for a in d["actions"]}))
print("action_users_set",sorted({a[1] for a in d["actions"]}))
# claimed vocabularies vs live: driver/var types live (none), SYN synonyms outside
syn2=re.compile(r"driven|fcurve|keyframe|animat",re.I)
names=[o["name"] for o in d["objects"] if syn2.search(o["name"]) and not audit.SYN.search(o["name"])]
print("synonym_names_outside_SYN",len(names),names)
print("count_outside",len(names))
# reviewer plants builder did not contain
listed={"Act":["Act",1,2,"local"]}
cd={"path":"location","idx":2,"type":"SCRIPTED","expr":"var*2","vars":[["var","SINGLE_PROP",["Cube"]]]}
def slot(anim): return {"kind":"object","name":"A","anim":anim}
plants=[
 ("titlecase-driver-type",slot({"drivers":[{**cd,"type":"Scripted"}]})),
 ("hyphen-var-type",slot({"drivers":[{**cd,"vars":[["var","SINGLE-PROP",["Cube"]]]}]})),
 ("singular-driver-key",slot({"driver":[cd]})),
 ("empty-expr",slot({"drivers":[{**cd,"expr":""}]})),
 ("no-vars-scripted",slot({"drivers":[{**cd,"vars":[]}]})),
 ("influence-2",slot({"drivers":[{**cd,"influence":2.0}]})),
 ("neg-idx",slot({"drivers":[{**cd,"idx":-1}]})),
 ("nla-empty-strips",slot({"nla":[["Track",[]]]})),
 ("nla-dict-track",slot({"nla":[{"name":"Track"}]})),
 ("action-lib-int",slot({"action":"Act","action_lib":3,"fcurves":[1,2]})),
 ("fcurves-strings",slot({"action":"Act","action_lib":"local","fcurves":["x","y"]})),
]
for n,s in plants: print("plant",n,audit.judge(s,listed))
print("plant action-users-float",audit.judge_action(["Act",1.0,2,"local"],{"Act":1}))
print("plant action-users-neg-assigned",audit.judge_action(["Act",-1,2,"local"],{"Act":1}))
# duplicate listed action names collapse in census listed dict
dd={"scene":{},"world":{},"objects":[],"materials":{},
    "actions":[["Act",1,1,"local"],["Act",1,1,"local"]]}
rows,arows=audit.census(dd)
print("plant dup-listed-actions",[r["verdict"] for r in arows])
# action assigned only via NLA strip reads orphan in assigned counts
dd2={"scene":{"anim":{"nla":[["T",[["S","Act",1,9]]]]}},"world":{},"objects":[],"materials":{},
     "actions":[["Act",1,1,"local"]]}
rows,arows=audit.census(dd2)
print("plant nla-only-action",rows[0]["verdict"],arows[0]["verdict"])
