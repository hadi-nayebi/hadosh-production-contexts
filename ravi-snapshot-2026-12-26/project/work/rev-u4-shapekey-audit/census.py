#!/usr/bin/env python3
"""REV-U4-SHAPEKEY-AUDIT independent census + unseen plants."""
import json, os, sys
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-shapekey-audit"))
import audit

dump = json.load(open(f"{PROJ}/unit4-build/dump/dump-v3.json"))
geom = json.load(open(f"{PROJ}/unit4-build/dump/geom-v3.json"))
sdna = json.load(open(f"{PROJ}/unit4-build/dump/sdna-v3.json"))
u3 = json.load(open(f"{PROJ}/unit3-build/dump/dump-v9.json"))

# independent census: blocks from geom, owners cross-checked in dump/sdna
owners = {o: m["shape_keys"] for o, m in geom["meshes"].items() if m.get("shape_keys")}
blocks = [(o, b["name"], b["curval"]) for o, sk in owners.items() for b in sk["blocks"]]
dump_owners = {o["name"] for o in dump["objects"] if (o.get("data") or {}).get("shape_keys")}
sdna_owners = {o for o, m in sdna["meshes"].items() if m.get("shape_keys")}
print(f"census owners {len(owners)} blocks {len(blocks)} "
      f"dump_owners {len(dump_owners)} sdna_owners {len(sdna_owners)} "
      f"symdiff {len(set(owners) ^ dump_owners) + len(set(owners) ^ sdna_owners)}")
print(f"census values zero {sum(v == 0 for _, _, v in blocks)} "
      f"one {sum(v == 1 for _, _, v in blocks)} "
      f"between {sum(0 < v < 1 for _, _, v in blocks)} "
      f"animated {sum(len(sk['animated']) for sk in owners.values())}")
# any shape_keys record outside geom meshes (curve/font/lattice owners)?
print(f"census dump_objects {len(dump['objects'])} geom_meshes {len(geom['meshes'])}")
# block record keys actually recorded
keys = sorted({k for sk in owners.values() for b in sk["blocks"] for k in b})
print(f"census block_record_keys {','.join(keys)}")
# U3 reference same owners/names?
u3sk = {o["name"]: o["data"]["shape_keys"] for o in u3["objects"]
        if (o.get("data") or {}).get("shape_keys")}
same = set(u3sk) == set(owners) and all(
    u3sk[o]["names"] == [b["name"] for b in owners[o]["blocks"]] for o in owners)
print(f"census u3_owners {len(u3sk)} u3_blocks {sum(v['n'] for v in u3sk.values())} same_owners_names {int(same)}")
# field synonym census, reviewer spellings
claimed, outside = audit.field_census(dump, geom, sdna)
print(f"census field claimed_shape_keys {claimed['shape_keys']} count_outside {sum(outside.values())}")
for spelling in ("morph_targets", "key_blocks", "shapekey", "blendshape", "sk_blocks"):
    c, o = audit.field_census({spelling: [{"name": "Curl", "curval": 1.0}]})
    print(f"plant field {spelling} claimed {sum(c.values())} outside {sum(o.values())}")

base = dict(owner="Plant owner", owner_kind="MESH", mesh="Plant mesh", key="Key",
            reference="Basis", name="Curl", index=1, value=0.5, animated=False,
            mute=None, slider_min=None, slider_max=None, relative=None,
            use_relative=None)
plants = [
    ("owner_kind SURFACE (Blender shape-key owner, unclaimed)", dict(owner_kind="SURFACE")),
    ("owner_kind LATTICE claimed", dict(owner_kind="LATTICE")),
    ("reference block value 1", dict(name="Basis", index=0, value=1.0)),
    ("index duplicate/wrong", dict(index=0)),
    ("index string", dict(index="1")),
    ("mesh blank", dict(mesh="")),
    ("key blank", dict(key="")),
    ("relative is self", dict(relative="Curl", use_relative=True)),
    ("value exactly slider_min declared", dict(value=-1.0, slider_min=-1.0, slider_max=2.0)),
    ("slider range zero width value at it", dict(value=0.5, slider_min=0.5, slider_max=0.5)),
    ("mute False recorded", dict(mute=False)),
    ("owner whitespace padded live name", dict(owner=" Plant owner ")),
]
for label, over in plants:
    rec = dict(base, **over)
    print(f"plant {label} class {audit.classify(rec)} verdict "
          f"{audit.judge(rec, {'Plant owner'}, ['Basis', 'Curl'])}")
# siblings=None path (judge without sibling context)
rec = dict(base, name="Basis")
print(f"plant duplicate name siblings None verdict {audit.judge(rec, {'Plant owner'}, None)}")
