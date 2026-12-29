"""Read-only Blender 4.3.2 regression probe. Supply -- report.json after -P inspect09.py.
Use a new report name each run. R4 names and design events are the reference.
R5: adapt object bindings if the rig changes. Visible motion still requires human review.
"""
import bpy, json, math, sys, statistics
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

root = Path(bpy.data.filepath).resolve().parents[1]
sys.path.insert(0, str(root / "kit"))
from clock09 import curve

output = Path(sys.argv[sys.argv.index("--")+1])
if output.exists():
    raise FileExistsError(output)
scene = bpy.context.scene
sc = scene.objects
spec = root/"unit9-build"/"spec"
def read(name):
    return json.loads((spec / (name+".json")).read_text())
at = curve(json.loads(scene["staging_clock"]))
def frame(t):
    return round(at(t*30+1))
def alpha(ob):
    return 0.0 if ob.hide_render else float(ob.color[3])
def xy(v):
    p = world_to_camera_view(scene,scene.camera,v)
    if p.z<=0: raise ValueError("Tip behind camera")
    return Vector((420*p.x,236*p.y))
def point(ob):
    return ob.matrix_world @ Vector((0,0,1))
def span(a,b):
    if not 1 <= a < b <= scene.frame_end:
        raise ValueError((a,b))
    return range(a,b+1)

# Names intentionally match the editable R4 rig. Fail clearly if a new rig needs binding.
banks=[o for o in sc if o.name.startswith("Words | English |") and o.name.endswith(" | head")]
seeds=[o for o in sc if o.name.startswith("Concept |") and o.name.endswith(" · head")]
if not banks or len(seeds)!=13: raise ValueError("Bind the English banks and 13 inherited tips")
spec_map=read("map")
pairs=read("examples")["pairs"]
limits=read("timing")
n=scene.frame_end
if n!=limits["frames"] or limits["samples"]!=1600*n:raise ValueError("Picture/sound clock mismatch")
r={"display":[420,236],"blender":bpy.app.version_string,"frames":n,
   "language_list":list(spec_map["language"]),"joined_frames":22106+n,
   "next_unit_frame":22107+n,"next_score_sample":22107462+1600*n,
   "checks":[],"pulls":[]}
if len(spec_map["language"])<13:r["checks"].append("Fewer than 13 languages")
if ("Persian" in spec_map["language"] or "ghayegh" in json.dumps(limits).casefold() or
    "tekne" not in json.dumps(limits).casefold() or "Turkish" not in spec_map["language"]):
    r["checks"].append("Check Turkish replacement in speech and map")

for i,pair in enumerate(pairs):
    names=pair["languages"]
    tips=[sc[f"Sentence tip | {i} | {lang} · head"] for lang in names]
    start=pair["start"]
    # Optional explicit R5 test windows use measured output frame numbers.
    first,last=pair.get("review_frames",[frame(start),frame(start+1.84)])
    distances=[]
    for f in span(first,last):
        scene.frame_set(f)
        origin=sc["Hub | common"].matrix_world.translation
        a,b=map(point,tips)
        angle=math.degrees((a-origin).angle(b-origin))
        distances.append({"frame":f,"px":round((xy(a)-xy(b)).length,3),"degrees":round(angle,3),
                         "min_alpha":round(min(map(alpha,tips)),4)})
    lo,hi=distances[0],distances[-1]
    visible=[p for p in distances if p["min_alpha"]>.1]
    if len(visible)<2: raise ValueError("Choose visible pull frames for " + str(names))
    r["pulls"].append({"pair":names,"first":lo,"last":hi,"first_visible":visible[0],
                       "last_visible":visible[-1],"samples":distances})
    if visible[-1]["px"] > visible[0]["px"] - 25. or visible[-1]["degrees"] >= visible[0]["degrees"]:
        r["checks"].append("Inspect convergence of " + " / ".join(names))
    print("PAIR", names, lo, hi,flush=True)
samples=[]
begin,end=spec_map.get("review_return_frames",[frame(81.7),frame(87.25)])
for f in span(begin,end):
    scene.frame_set(f)
    a=max(map(alpha,banks))
    b=max(map(alpha,seeds))
    samples.append(dict(frame=f,bank=round(a,5),inherited=round(b,5),
                        combined_max=round(max(a,b),5),readable_seeds=sum(alpha(o)>.34 for o in seeds)))
r["return_samples"]=samples
r["weakest_return"]=min(samples,key=lambda q:q["combined_max"])
if any(p['readable_seeds']!=13 or p['inherited']<.9 for p in samples):
    r['checks'].append('Lost inherited core on return')
if r["weakest_return"]["combined_max"]<.15:
    r["checks"].append("Both English head groups fade together on return")
print("RETURN",r["weakest_return"],flush=True)
print("INSPECT",r["checks"],flush=True)
with output.open("x") as out: json.dump(r,out,indent=2,ensure_ascii=False)

if r['checks']:raise AssertionError(r['checks'])
