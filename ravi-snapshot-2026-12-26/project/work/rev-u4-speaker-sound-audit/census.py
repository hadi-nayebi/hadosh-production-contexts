#!/usr/bin/env python3
"""Independent census for REV-U4-SPEAKER-SOUND-AUDIT."""
import json, os, re, sys
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
KINDS = {"MESH","CURVE","SURFACE","META","FONT","HAIR","POINTCLOUD",
 "VOLUME","GPENCIL","ARMATURE","LATTICE","EMPTY","LIGHT",
 "LIGHT_PROBE","CAMERA","SPEAKER"}
def census(label, path, extras=()):
    d = json.load(open(path)); objs = d["objects"]
    kinds = Counter(o.get("type") for o in objs)
    print(label, "objects", len(objs),
          " ".join(f"{k} {kinds[k]}" for k in sorted(kinds, key=str)),
          "count_outside", sum(n for k,n in kinds.items() if k not in KINDS))
    print(label, "speaker_objects", kinds["SPEAKER"],
          "speaker_key_on_objects", sum("speaker" in o for o in objs),
          "dup_names", len(objs)-len({o["name"] for o in objs}))
    pat = re.compile(r"speaker|sound|audio|aud_", re.I)
    hits = Counter()
    def walk(x):
        if isinstance(x, dict):
            for k,v in x.items():
                if isinstance(k,str) and pat.search(k): hits[k]+=1
                walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(d)
    for e in extras: walk(json.load(open(e)))
    print(label, "synonym_keys", dict(hits),
          "count_outside_claimed",
          sum(n for k,n in hits.items() if k!="sound_datablocks"))
    return d
census("u4", f"{PROJ}/unit4-build/dump/dump-v3.json",
       [f"{PROJ}/unit4-build/dump/{n}-v3.json" for n in ("geom","sdna","extras")])
for n in ("geom","sdna"):
    d=json.load(open(f"{PROJ}/unit4-build/dump/{n}-v3.json"))
    print(n, "sound_datablocks", d["scene"]["sound_datablocks"])
census("reference_u3", f"{PROJ}/unit3-build/dump/dump-v9.json")
src = open(f"{PROJ}/unit1-inventory/inv_method/dump_build.py").read()
print("extractor speaker", src.count("speaker"), "sounds", src.count("sounds"),
      "audio", src.count("audio"))
# unseen plants through builder classify()+judge()
sys.path.insert(0, f"{PROJ}/work/u4-speaker-sound-audit")
import audit
base = dict(owner="P", owner_kind="SPEAKER", speaker="Plant speaker",
  sound="Plant sound", volume=1.0, volume_min=0.0, volume_max=1.0,
  pitch=1.0, attenuation=1.0, cone_angle_inner=360.0,
  cone_angle_outer=360.0, cone_volume_outer=1.0,
  distance_reference=1.0, distance_max=100.0, muted=False,
  filepath="//p.wav", packed=False, channels="STEREO",
  samplerate=48000, use_mono=False)
plants = [
 ("padded channels", dict(channels=" STEREO")),
 ("channels suffix", dict(channels="STEREO2")),
 ("tuple owner kind", dict(owner_kind=("SPEAKER",))),
 ("GREASEPENCIL kind", dict(owner_kind="GREASEPENCIL")),
 ("speaker on MESH recorded", dict(owner_kind="MESH")),
 ("huge attenuation", dict(attenuation=1e308)),
 ("huge samplerate", dict(samplerate=10**9)),
 ("negative samplerate", dict(samplerate=-48000)),
 ("empty filepath", dict(filepath="")),
 ("blank owner", dict(owner="")),
 ("dup siblings omitted", dict()),
 ("case-variant sibling", dict()),
 ("distance_max below reference", dict(distance_max=0.5)),
 ("volume_min above volume", dict(volume=0.2, volume_min=0.5)),
 ("int use_mono", dict(use_mono=1)),
 ("sound padded", dict(sound=" Plant sound")),
]
for label, over in plants:
    rec = dict(base, **over)
    sib = None if label=="dup siblings omitted" else \
        ["Plant speaker","plant speaker"] if label=="case-variant sibling" \
        else ["Plant speaker"]
    print("plant", label, "class", audit.classify(rec),
          "verdict", audit.judge(rec, sib))
