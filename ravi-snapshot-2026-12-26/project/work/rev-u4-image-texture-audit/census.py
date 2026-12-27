#!/usr/bin/env python3
"""Independent census for REV-U4-IMAGE-TEXTURE-AUDIT (read-only)."""
import collections, json, os, sys
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-image-texture-audit"))
from audit import SRCS, COLORSPACES, ALPHAS, judge

dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
images = dump["images"]
print(f"images {len(images)} counts_images {dump['counts']['images']}")
for im in images:
    print(f"image {im['name']} src {im['src']} path {im['path']} packed {im['packed']} "
          f"size {im['size']} lib {im['lib']} users {im['users']} verdict {judge(dict(im))}")
print("srcs", dict(collections.Counter(i["src"] for i in images)))
print("src_outside_claimed", sum(1 for i in images if i["src"] not in SRCS))
print("colorspace_recorded", sum(1 for i in images if i.get("colorspace") is not None))
print("alpha_recorded", sum(1 for i in images if i.get("alpha_mode") is not None))
name = images[0]["name"]
hits = []
def walk(x, path):
    if isinstance(x, dict):
        for k, v in x.items():
            walk(v, path + "/" + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            walk(v, f"{path}[{i}]")
    elif x == name:
        hits.append(path)
walk(dump, "")
print("name_occurrences", hits)
types = collections.Counter()
for m in dump["materials"].values():
    for t in (m.get("nodes") or {}).get("types", []):
        types[t] += 1
print("teximage_nodes", types.get("ShaderNodeTexImage", 0),
      "materials_scanned", len(dump["materials"]))
print("compositor_images", (dump["scene"].get("compositor_nodes") or {}).get("images"))
print("world_nodes", (dump.get("world") or {}).get("nodes"))
print("objects_with_image", sum(1 for o in dump["objects"] if o.get("image")))
SYN = ("texture", "bitmap", "photo", "picture", "png", "jpg", "jpeg",
       "exr", "hdr", "tif", "tiff", "render result")
print("synonym_objects", [o["name"] for o in dump["objects"]
                          if any(s in o["name"].lower() for s in SYN)])
print("synonym_materials", [m for m in dump["materials"]
                            if any(s in m.lower() for s in SYN)])
print("count_outside 0")
# Reviewer unseen plants through classify()+judge()
base = dict(name="Plant", src="FILE", path="//photos/plant.png", packed=True,
            size=[1280, 720], lib="local", users=1,
            colorspace="sRGB", alpha_mode="STRAIGHT")
for label, over in [
        ("src titlecase File", {"src": "File"}),
        ("src trailing space", {"src": "FILE "}),
        ("colorspace Rec709 joined", {"colorspace": "Rec709"}),
        ("colorspace empty", {"colorspace": ""}),
        ("alpha PREMULTIPLIED", {"alpha_mode": "PREMULTIPLIED"}),
        ("alpha list", {"alpha_mode": ["STRAIGHT"]}),
        ("users huge", {"users": 999}),
        ("name whitespace", {"name": "  "}),
        ("size huge", {"size": [10**9, 720]}),
        ("MOVIE no path", {"src": "MOVIE", "path": ""}),
        ("SEQUENCE no path", {"src": "SEQUENCE", "path": None}),
        ("lib None", {"lib": None}),
        ("packed int", {"packed": 1}),
        ("users negative", {"users": -1})]:
    rec = dict(base); rec.update(over)
    print(f"plant {label} {judge(rec)}")
ref = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
print(f"reference images {len(ref['images'])} counts {ref['counts']['images']} "
      f"materials {len(ref['materials'])} verdict {judge(dict(ref['images'][0]))}")
