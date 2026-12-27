import json, os, sys, shutil, subprocess, tempfile
from collections import Counter
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ,"work/u4-custom-props-audit"))
import audit
for tag,path in [("u4","unit4-build/dump/dump-v3.json"),("u3","unit3-build/dump/dump-v9.json")]:
    d=json.load(open(os.path.join(PROJ,path))); rows=audit.rows_of(d)
    by={}
    for r in rows: by.setdefault((r["owner_kind"],r["owner"]),[]).append(r)
    v=Counter(audit.judge(r,by[(r["owner_kind"],r["owner"])]) for r in rows)
    s=Counter(audit.classify(r) for r in rows)
    print(tag,"rows",len(rows),"verdicts",dict(v),"shapes",dict(s),
          "keys",len({r['key'] for r in rows}),"kv",len({(r['key'],r['value']) for r in rows}),
          "objects",len(d["objects"]),"owners",sum(1 for o in d["objects"] if o.get("custom_props")),
          "scene",len(d["scene"].get("custom_props") or {}),
          "maxlen",max(len(r['value']) for r in rows),
          "types",dict(Counter(o["type"] for o in d["objects"])),
          "nonstring",sum(1 for r in rows if not isinstance(r['value'],str)))
    print(tag,"keycounts",dict(Counter(r['key'] for r in rows).most_common()))
# extractor source
src=open(os.path.join(PROJ,"unit1-inventory/inv_method/dump_build.py")).read()
for tok in ["custom_props","[:200]","[:120]","startswith(\"_\")","startswith('_')","cycles"]:
    print("extractor token",tok,src.count(tok))
# unseen plants
base={"owner":"P","owner_kind":"MESH","key":"lesson","value":"4"}
def P(**kw):
    r=dict(base); r.update(kw); return r
plants=[P(owner_kind="LIGHT_PROBE"),P(owner_kind="GREASEPENCIL"),P(owner_kind="SCENE "),
 P(key="Cycles"),P(key=" cycles"),P(key="lesson\n"),P(value="nan"),P(value="inf"),
 P(value="9"*100),P(value="1e999"),P(value="<bpy id property array [0]>"),
 P(value='<bpy id prop: owner="S", name="cycles", address=0xABC123>'),
 P(value="[1, 2]"),P(value="{bad json"),P(key="lesson",value="04"),
 P(owner_kind="CURVE",key="cycles"),P(value="True ")]
for r in plants: print("plant",r["owner_kind"],repr(r["key"]),repr(r["value"][:40]),audit.classify(r),audit.judge(r,(r,)))
# scratch rerun diff
tmp=tempfile.mkdtemp(); shutil.copy(os.path.join(PROJ,"work/u4-custom-props-audit/audit.py"),tmp+"/audit.py")
for args,log in [(["--known-bad"],"known-bad.log"),([],"run.log")]:
    out=subprocess.run([sys.executable,tmp+"/audit.py"]+args,capture_output=True,text=True)
    want=open(os.path.join(PROJ,"work/u4-custom-props-audit",log)).read()
    print("rerun",log,"rc",out.returncode,"diff_empty",out.stdout==want)
print("csv identical",open(tmp+"/props.csv","rb").read()==open(os.path.join(PROJ,"work/u4-custom-props-audit/props.csv"),"rb").read())
# GEN decisions
ops=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
d=json.load(open(ops+"/jobs.json")); b={j['id']:j for j in d['jobs']}
t=b['U4-GEN-INPUTS']['task']; i=t.find("Consumer requirement from U4-CUSTOM-PROPS-AUDIT")
print("gen segment:",t[i:i+1400])
print("gen depends audit","U4-CUSTOM-PROPS-AUDIT" in b['U4-GEN-INPUTS']['depends_on'])
