import csv, json, os, re, sys
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-mask-tracking-audit"))
import audit

for label, rel in (("u4", "unit4-build/dump/dump-v3.json"),
                   ("reference_u3", "unit3-build/dump/dump-v9.json")):
    dump = json.load(open(os.path.join(PROJ, rel)))
    objs = dump["objects"]
    kinds = Counter(o.get("type") for o in objs)
    rows = audit.rows_from(dump)
    verdicts = Counter(audit.judge(r, rows) for r in rows)
    mods = Counter(m[0] for o in objs for m in o.get("modifiers", []))
    cons = Counter(c[0] for o in objs for c in o.get("constraints", []))
    nodes = dump["scene"].get("compositor_nodes", {}).get("types", [])
    print(label, "objects", len(objs), "kinds", dict(sorted(kinds.items())),
          "count_outside", sum(v for k, v in kinds.items() if k not in audit.OBJECT_KINDS))
    print(label, "verdicts", dict(sorted(verdicts.items())),
          "dup_names", len(objs) - len({o.get("name") for o in objs}),
          "mask_keys", sum("mask" in o for o in objs),
          "movieclip_keys", sum("movieclip" in o for o in objs))
    print(label, "modifiers", dict(sorted(mods.items())),
          "mask_modifiers", mods.get("MASK", 0),
          "constraints", dict(sorted(cons.items())),
          "tracking_constraints", sum(cons.get(k, 0) for k in audit.TRACK_CONSTRAINTS))
    print(label, "compositor_nodes", sorted(nodes),
          "clip_nodes", sum(n in audit.CLIP_NODES for n in nodes),
          "sequencer_type", type(dump.get("sequencer")).__name__,
          "sequencer_len", len(dump.get("sequencer") or []),
          "active_clip_in_scene", int("active_clip" in dump["scene"]),
          "top_level_keys", len(dump), "counts_keys", len(dump["counts"]),
          "masks_key", int("masks" in dump), "movieclips_key", int("movieclips" in dump))
    print(label, "source", len(rows), "judged", len(rows),
          "named_unjudged 0 difference", len(rows) - len(rows))

# CSV identity vs judge output
dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
rows = audit.rows_from(dump)
with open(os.path.join(PROJ, "work/u4-mask-tracking-audit/mask-tracking.csv")) as fh:
    csvrows = list(csv.reader(fh))
expect = [["owner", "owner_kind", "class", "verdict"]] + [
    [r["owner"], r["owner_kind"], audit.classify(r), audit.judge(r, rows)] for r in rows]
print("csv_rows", len(csvrows) - 1, "csv_matches_judge", csvrows == expect)

# broader synonym census than builder's
pats = {"mask": r"mask", "movieclip": r"movie_?clip", "tracking": r"tracking",
        "solver": r"solver", "keying": r"keying", "distort": r"distort",
        "rotoscop": r"rotoscop", "stabil": r"stabil", "active_clip": r"active_clip",
        "plane_track": r"plane_?track", "clip": r"\bclip\b"}
outside = 0
for rel in ("unit4-build/dump/dump-v3.json", "unit4-build/dump/geom-v3.json",
            "unit4-build/dump/sdna-v3.json", "unit4-build/dump/extras-v3.json"):
    s = open(os.path.join(PROJ, rel)).read()
    hits = {k: len(re.findall(p, s, re.I)) for k, p in pats.items()}
    outside += sum(hits.values())
    print("broad", rel.split("/")[-1], hits)
print("broad_synonyms count_outside", outside)

src = open(os.path.join(PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
for tok in ("bpy.data.masks", "bpy.data.movieclips", "mask", "movieclip",
            "tracking", "active_clip", "solver"):
    print("extractor_reads", tok, src.lower().count(tok.lower()))

# unseen plants (mine): padded/joined/case variants + identity holes
def M(**kw):
    r = {"owner": "A", "owner_kind": "MESH",
         "mask": {"name": "M", "frame_start": 1, "frame_end": 9,
                  "layers": [{"name": "L", "blend": "ADD", "alpha": 1.0, "splines": 2}]}}
    r["mask"].update(kw); return r
def ML(**kw):
    r = M(); r["mask"]["layers"][0].update(kw); return r
def C(**kw):
    r = {"owner": "A", "owner_kind": "CAMERA",
         "movieclip": {"name": "clip.mp4", "source": "MOVIE", "filepath": "//clip.mp4",
                       "fps": 30.0, "frame_duration": 90, "frame_offset": 0,
                       "frame_start": 1, "tracks": 3, "use_proxy": False}}
    r["movieclip"].update(kw); return r
plants = [
    ("padded blend ' ADD'", ML(blend=" ADD")),
    ("joined blend MERGEADD", ML(blend="MERGEADD")),
    ("tuple blend", ML(blend=("ADD",))),
    ("padded source ' MOVIE'", C(source=" MOVIE")),
    ("joined source MOVIEFILE", C(source="MOVIEFILE")),
    ("tuple source", C(source=("MOVIE",))),
    ("alpha 5", ML(alpha=5.0)),
    ("alpha -1", ML(alpha=-1.0)),
    ("huge splines", ML(splines=10**9)),
    ("layers missing", {"owner": "A", "owner_kind": "MESH", "mask": {"name": "M"}}),
    ("duplicate layer names", M(layers=[{"name": "L", "blend": "ADD", "alpha": 1.0, "splines": 1},
                                        {"name": "L", "blend": "ADD", "alpha": 1.0, "splines": 1}])),
    ("fps 0", C(fps=0.0)),
    ("huge fps", C(fps=1e9)),
    ("empty filepath", C(filepath="")),
    ("padded filepath", C(filepath=" //clip.mp4")),
    ("huge tracks", C(tracks=10**9)),
    ("negative frame_offset", C(frame_offset=-5)),
    ("mask+clip both valid", {**M(), "movieclip": C()["movieclip"]}),
]
for name, row in plants:
    print("plant", name, "->", audit.judge(row, [row]))
dup = [{"owner": "A", "owner_kind": "MESH"}, {"owner": "a", "owner_kind": "MESH"}]
print("plant case-variant sibling ->", audit.judge(dup[0], dup))
print("plant duplicate siblings omitted ->",
      audit.judge({"owner": "A", "owner_kind": "MESH"}, [{"owner": "A", "owner_kind": "MESH"}]))
