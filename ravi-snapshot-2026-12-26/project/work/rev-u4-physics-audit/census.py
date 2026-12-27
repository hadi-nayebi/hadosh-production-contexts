#!/usr/bin/env python3
"""REV-U4-PHYSICS-AUDIT independent census + unseen plants."""
import json, math, os, re, sys
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-physics-audit"))
import audit

KINDS16 = {"MESH","CURVE","SURFACE","META","FONT","HAIR","POINTCLOUD",
           "VOLUME","GPENCIL","ARMATURE","LATTICE","EMPTY","LIGHT",
           "LIGHT_PROBE","CAMERA","SPEAKER"}
PHYS_MODS = {"CLOTH","SOFT_BODY","FLUID","COLLISION","DYNAMIC_PAINT",
             "OCEAN","PARTICLE_SYSTEM","MESH_CACHE","SURFACE_DEFORM"}

def census(label, dump, extras=()):
    objs = dump["objects"]
    kinds = Counter(o.get("type") for o in objs)
    mods = Counter(m[0] for o in objs for m in (o.get("modifiers") or []))
    names = [o["name"] for o in objs]
    print(f"{label} objects {len(objs)} kinds " +
          " ".join(f"{k} {kinds[k]}" for k in sorted(kinds, key=str)) +
          f" count_outside {sum(n for k,n in kinds.items() if k not in KINDS16)}")
    print(f"{label} rigid_body_key {sum('rigid_body' in o for o in objs)} "
          f"field_key {sum('field' in o for o in objs)} "
          f"blank_names {sum(not n.strip() or n != n.strip() for n in names)} "
          f"dup_names {len(names) - len(set(names))}")
    print(f"{label} modifiers " + " ".join(f"{k} {mods[k]}" for k in sorted(mods)) +
          f" physics_modifiers_broad {sum(mods[m] for m in PHYS_MODS)}")
    scene = dump.get("scene") or {}
    print(f"{label} scene_keys {len(scene)} rigid_body_world "
          f"{int('rigid_body_world' in scene)} gravity {int('gravity' in scene)}")
    # broader synonym census than builder's: force-field type names,
    # joined rigidbody, point cache, sim cache spellings
    pat = re.compile(r"rigid|cloth|soft_?body|fluid|collision|physics"
                     r"|force_?field|dynamic_?paint|ocean|smoke|bake"
                     r"|point_?cache|vortex|turbulence|harmonic|magnetic"
                     r"|lennard|boid|wind|charge|gravity|simulat", re.I)
    hits = Counter()
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    hits[k] += 1
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for d in (dump,) + tuple(extras):
        walk(d)
    print(f"{label} broad_synonyms count_outside {sum(hits.values())} " +
          " ".join(f"{k}:{n}" for k, n in sorted(hits.items())))

u4 = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
extras = [json.load(open(os.path.join(PROJ, f"unit4-build/dump/{n}-v3.json")))
          for n in ("geom", "sdna", "extras")]
census("u4", u4, extras)
u3 = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
census("reference_u3_source", u3)
src = open(os.path.join(PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
for t in ("rigid_body", "force_field", "field", "gravity", "point_cache"):
    print(f"extractor_{t}_reads {src.count(t)}")

# unseen plants through classify()+judge()
base = dict(owner="Plant owner", owner_kind="MESH",
            rigid_body=dict(type="ACTIVE", mass=1.0, enabled=True))
def body(**kw):
    b = dict(type="ACTIVE", mass=1.0, enabled=True); b.update(kw)
    return dict(rigid_body=b)
plants = [
    ("padded type", body(type="ACTIVE "), None),
    ("case-variant type", body(type="Active"), None),
    ("tuple type", body(type=("ACTIVE",)), None),
    ("huge mass", body(mass=1e308), None),
    ("mass just below floor", body(mass=0.0009999), None),
    ("body on camera", dict(owner_kind="CAMERA"), None),
    ("body on light", dict(owner_kind="LIGHT"), None),
    ("extra body keys", body(collision_shape="NONSENSE", friction=-5), None),
    ("missing enabled", dict(rigid_body=dict(type="ACTIVE", mass=1.0)), None),
    ("missing mass", dict(rigid_body=dict(type="ACTIVE", enabled=True)), None),
    ("blank owner absent field", dict(owner="", rigid_body=None), None),
    ("duplicate siblings omitted", {}, ["Other owner"]),
    ("case-variant sibling", {}, ["plant owner", "Plant owner"]),
    ("greasepencil kind", dict(owner_kind="GREASEPENCIL"), None),
    ("enabled string", body(enabled="yes"), None),
]
for label, over, sib in plants:
    rec = dict(base, **over)
    print(f"plant {label} class {audit.classify(rec)} "
          f"verdict {audit.judge(rec, sib)}")
