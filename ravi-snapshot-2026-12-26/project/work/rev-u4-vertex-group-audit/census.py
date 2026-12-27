#!/usr/bin/env python3
"""REV-U4-VERTEX-GROUP-AUDIT independent census + unseen plants."""
import json, os, re, sys
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-vertex-group-audit"))
import audit

def census(label, dump, extra=()):
    objs = dump["objects"]
    kinds = Counter(o.get("type") for o in objs)
    owners = {"MESH","CURVE","SURFACE","LATTICE","FONT"}
    non = {"EMPTY","CAMERA","LIGHT","ARMATURE"}
    unrec = sum(kinds[k] for k in owners); passnone = sum(kinds[k] for k in non)
    outside = sum(n for k,n in kinds.items() if k not in owners|non)
    mods = Counter(m[0] for o in objs for m in (o.get("modifiers") or []))
    modshape = Counter(len(m) for o in objs for m in (o.get("modifiers") or []))
    modtail = Counter(json.dumps(m[2:]) for o in objs for m in (o.get("modifiers") or []))
    print(f"{label} objects {len(objs)} kinds " + " ".join(f"{k} {kinds[k]}" for k in sorted(kinds,key=str)))
    print(f"{label} unrecorded {unrec} pass_none {passnone} count_outside {outside} sum {unrec+passnone+outside}")
    print(f"{label} modifiers " + " ".join(f"{k} {mods[k]}" for k in sorted(mods)) + f" shapes {dict(modshape)} tails {dict(modtail)}")
    # broad synonym census: any dict key mentioning group/weight/vertex/deform
    pat = re.compile(r"group|weight|vertex|deform|vgroup|dvert", re.I)
    hits = Counter()
    def walk(x):
        if isinstance(x, dict):
            for k,v in x.items():
                if isinstance(k,str) and pat.search(k): hits[k]+=1
                walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    for doc in (dump,)+extra: walk(doc)
    print(f"{label} broad_key_hits " + (" ".join(f"{k}:{n}" for k,n in sorted(hits.items())) or "none"))
    # data attrs across all object data families
    attrs = Counter()
    for o in objs:
        d = o.get("data")
        if isinstance(d, dict) and "attrs" in d: attrs[tuple(d["attrs"])] += 1
    print(f"{label} attr_combos {len(attrs)} " + " ".join(f"{'+'.join(k)}:{n}" for k,n in sorted(attrs.items())))
    # custom props naming groups/weights (values are strings)
    cp = Counter()
    for o in objs:
        for k in (o.get("custom_props") or {}):
            if pat.search(k): cp[k]+=1
    print(f"{label} custom_prop_group_keys " + (" ".join(f"{k}:{n}" for k,n in sorted(cp.items())) or "none"))

u4 = json.load(open(f"{PROJ}/unit4-build/dump/dump-v3.json"))
extras = tuple(json.load(open(f"{PROJ}/unit4-build/dump/{n}-v3.json")) for n in ("geom","sdna","extras"))
census("u4", u4, extras)
u3 = json.load(open(f"{PROJ}/unit3-build/dump/dump-v9.json"))
census("reference_u3", u3)
src = open(f"{PROJ}/unit1-inventory/inv_method/dump_build.py").read()
print("extractor vertex_groups reads", src.count("vertex_groups"),
      "vertex_group reads", src.count("vertex_group"))
print("extractor modifier lines:", [l.strip()[:110] for l in src.splitlines() if "modifiers" in l][:6])

base = dict(owner="Plant", owner_kind="MESH", group="Bevel limit", index=0,
            n_weighted=12, wmin=0.0, wmax=1.0, lock_weight=False, consumer="BEVEL")
plants = [
 ("gpencil owner absent", dict(group=None, owner_kind="GPENCIL")),
 ("volume owner absent", dict(group=None, owner_kind="VOLUME")),
 ("curves owner absent", dict(group=None, owner_kind="CURVES")),
 ("pointcloud owner absent", dict(group=None, owner_kind="POINTCLOUD")),
 ("light_probe absent", dict(group=None, owner_kind="LIGHT_PROBE")),
 ("speaker absent", dict(group=None, owner_kind="SPEAKER")),
 ("group on empty consumed", dict(owner_kind="EMPTY")),
 ("group on camera consumed", dict(owner_kind="CAMERA")),
 ("group on armature consumed", dict(owner_kind="ARMATURE")),
 ("nonsense consumer", dict(consumer="NONSENSE")),
 ("lowercase consumer", dict(consumer="bevel")),
 ("huge index", dict(index=10**9)),
 ("huge n_weighted", dict(n_weighted=10**12)),
 ("zero weighted consumed", dict(n_weighted=0)),
 ("padded group name", dict(group=" Bevel limit ")),
 ("case variant sibling", dict(group="bevel limit")),
 ("owner missing kind", dict(owner_kind=None)),
 ("group int", dict(group=7)),
 ("wmin int zero wmax int one", dict(wmin=0, wmax=1)),
]
for label, over in plants:
    rec = dict(base, **over)
    sib = ["Bevel limit", "bevel limit"] if label=="case variant sibling" else [rec["group"]] if isinstance(rec["group"],str) else []
    print(f"plant {label} class {audit.classify(rec)} verdict {audit.judge(rec, sib)}")
# duplicate index, distinct names: judge sees one row at a time
print("plant duplicate index rows", audit.judge(dict(base, group="A", index=0), ["A"]),
      audit.judge(dict(base, group="B", index=0), ["B"]))
