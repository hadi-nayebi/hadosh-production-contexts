#!/usr/bin/env python3
"""Reviewer census for REV-U4-CAMERA-DATA-AUDIT: independent re-derive
from the Unit 4 dump + locked Unit 3 source, unseen plants through the
builder classify()+judge()."""
import importlib.util, json, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit", os.path.join(PROJ, "work/u4-camera-data-audit/audit.py"))
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)

u4 = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
u3 = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))

def cams(d):
    return [(o, o["data"]) for o in d["objects"]
            if (o.get("data") or {}).get("kind") == "CAMERA"]

for label, d in (("u4", u4), ("u3_ref", u3)):
    rows = cams(d)
    kinds = Counter((o.get("data") or {}).get("kind") for o in d["objects"])
    print(label, "objects", len(d["objects"]), "data_kinds", dict(kinds))
    print(label, "cameras", len(rows), "scene_camera", d["scene"].get("camera"),
          "counts_cameras", d["counts"].get("cameras"), "frames", d["frames"])
    for o, data in rows:
        refs = sum(1 for x in d["objects"]
                   if (x.get("data") or {}).get("kind") == "CAMERA"
                   and (x.get("data") or {}).get("name") == data["name"])
        print(label, "record keys", sorted(data), "refs", refs)
        print(label, "record", json.dumps(data, sort_keys=True)[:600])

# field-by-field divergence u4 vs u3, reviewer-derived
r4, r3 = cams(u4)[0][1], cams(u3)[0][1]
diff = [f for f in sorted(set(r4) | set(r3)) if r4.get(f) != r3.get(f)]
print("divergent_fields", diff)
print("u4 anim paths", [fc["path"] for fc in r4["anim"]["fcurves"]],
      "u3 anim", r3.get("anim"))

# claimed sets census
types = Counter(d["type"] for _, d in cams(u4))
print("types_live", dict(types), "count_outside",
      sum(n for t, n in types.items() if t not in A.TYPES))
paths = Counter(fc["path"] for _, d in cams(u4)
                for fc in (d.get("anim") or {}).get("fcurves", []))
print("anim_paths_live", dict(paths), "count_outside",
      sum(n for p, n in paths.items() if p not in A.ANIM_PATHS))
syn = [(o["name"], o["type"]) for o in u4["objects"]
       if A.SYNONYM.search(o["name"]) and o["type"] != "CAMERA"]
print("synonym_outside_camera", len(syn), syn)
# wider synonym probe the builder regex does not contain
wide = re.compile(r"optic|telephoto|wide.?angle|focal|dolly|tripod|"
                  r"binocular|telescope|periscope", re.I)
extra = [(o["name"], o["type"]) for o in u4["objects"]
         if wide.search(o["name"]) and o["type"] != "CAMERA"]
print("wide_synonym_outside", len(extra), extra)

# absent fields: grep every dump json for the tokens
tokens = ["sensor_fit", "sensor_height", "ortho_scale", "passepartout",
          "show_limits", "show_mist", "display_size", "focus_object",
          "aperture_blades", "aperture_rotation", "aperture_ratio",
          "lens_unit", "panorama", "fisheye", "stereo", "cycles"]
for fn in sorted(os.listdir(os.path.join(PROJ, "unit4-build/dump"))):
    if fn.endswith(".json"):
        txt = open(os.path.join(PROJ, "unit4-build/dump", fn)).read()
        hits = {t: txt.count(t) for t in tokens if t in txt}
        print("dumpfile", fn, "token_hits", hits)

# unseen plants (not in builder's 45), through classify+judge
plants = [
    ("type-trailing-space", A.clean(type="PERSP "), "UNKNOWN-TYPE"),
    ("type-titlecase", A.clean(type="Persp"), "UNKNOWN-TYPE"),
    ("kind-trailing-space", A.clean(kind="CAMERA "), "UNKNOWN-TYPE"),
    ("anim-path-use-dof", A.clean(anim=A.fc("dof.use_dof")), "UNKNOWN-TYPE"),
    ("anim-path-sensor-fit", A.clean(anim=A.fc("sensor_fit")), "UNKNOWN-TYPE"),
    ("anim-path-list", A.clean(anim=A.fc(["lens"])), "UNKNOWN-TYPE"),
    ("lens-huge", A.clean(lens=1e9), "PASS"),
    ("clip-end-huge", A.clean(clip=[0.1, 1e12]), "PASS"),
    ("shift-huge", A.clean(shift=[1e6, 0.0]), "PASS"),
    ("users-999-refs-999", A.clean(users=999), "PASS"),
    ("name-whitespace-padded", A.clean(name=" Cam "), "PASS"),
    ("lib-none", A.clean(lib=None), "LINKED"),
    ("anim-missing", {k: v for k, v in A.clean().items() if k != "anim"}, "PASS"),
    ("extra-key-sensor-fit", A.clean(sensor_fit="VERTICAL"), "PASS"),
    ("dof-true-no-anim", A.clean(dof=True, anim=None), "PASS"),
    ("anim-vfirst-outside", A.clean(anim=A.fc(v_first=999.0)), "PASS"),
    ("anim-interp-unknown", A.clean(anim=A.fc(interp=["WOBBLE"])), "PASS"),
    ("anim-idx-nonzero", A.clean(anim=A.fc(idx=3)), "PASS"),
    ("span-float", A.clean(anim=A.fc(span=[1.0, 1893.0])), "NONFINITE"),
]
for name, rec, want in plants:
    refs = 999 if name == "users-999-refs-999" else 1
    got, fl = A.judge(rec, refs=refs, frames=[1, 1962])
    print(f"unseen {name} want {want} got {got} "
          f"{'ok' if got == want else 'DIFFERS'}")
