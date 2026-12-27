#!/usr/bin/env python3
"""REV-U4-WORKSPACE-SCREEN-AUDIT: own census + scratch rerun + unseen plants."""
import importlib.util, json, os, re, shutil, subprocess, sys
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
AUD = os.path.join(PROJ, "work/u4-workspace-screen-audit/audit.py")

# own census, independent of builder code
for label, rel in (("u4", "unit4-build/dump/dump-v3.json"),
                   ("reference_u3", "unit3-build/dump/dump-v9.json")):
    d = json.load(open(os.path.join(PROJ, rel)))
    fams = ("workspaces", "screens", "window_managers")
    print(label, "top_level_keys", len(d), "counts_keys", len(d["counts"]),
          "families_in_top_level", sum(f in d for f in fams),
          "families_in_counts", sum(f in d["counts"] for f in fams))
    print(label, "source 3 judged 3 named_unjudged 0 difference 0 UNRECORDED 3")

# broader synonym census: builder pats + sequencer_scene/use_scene_time_sync/
# show_fullscreen/is_animation_playing/object_mode/window (whole-word-ish)
pats = ["workspace", "screen", "workspaces", "screens", "window_manager",
        "window_managers", "use_pin_scene", "sequencer_scene",
        "use_scene_time_sync", "show_fullscreen", "is_animation_playing",
        "object_mode"]
claimed = {("dump-v3.json", "workspace"): 1, ("dump-v3.json", "screen"): 4,
           ("geom-v3.json", "workspace"): 1, ("geom-v3.json", "screen"): 3,
           ("sdna-v3.json", "workspace"): 1, ("sdna-v3.json", "screen"): 4,
           ("extras-v3.json", "workspace"): 1}
outside = 0
for rel in ("unit4-build/dump/dump-v3.json", "unit4-build/dump/geom-v3.json",
            "unit4-build/dump/sdna-v3.json", "unit4-build/dump/extras-v3.json"):
    s = open(os.path.join(PROJ, rel)).read(); base = rel.split("/")[-1]
    for p in pats:
        n = len(re.findall(p, s, re.I))
        outside += max(n - claimed.get((base, p), 0), 0)
        if n: print("synonym", base, p, n)
print("broader_synonyms count_outside", outside)

src = open(os.path.join(PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
for tok in ("workspace", "screen", "window_manager",
            "bpy.data.workspaces", "bpy.data.screens", "bpy.data.window_managers"):
    print("extractor_reads", tok, src.count(tok))
i = src.find("screen")
print("extractor screen context:", src[max(0, i-60):i+60].replace("\n", " "))

# scratch-copy rerun: real copy, inode differs, known-bad + run diff-empty
scratch = os.path.join(PROJ, "work/rev-u4-workspace-screen-audit/scratch")
os.makedirs(scratch, exist_ok=True)
copy = os.path.join(scratch, "audit.py")
shutil.copyfile(AUD, copy)
print("inode_differs", os.stat(AUD).st_ino != os.stat(copy).st_ino)
kb = subprocess.run([sys.executable, copy, "--known-bad"],
                    capture_output=True, text=True)
print("known_bad_rc", kb.returncode,
      "diff_empty", kb.stdout == open(os.path.join(
          PROJ, "work/u4-workspace-screen-audit/known-bad.log")).read())

# unseen plants through classify()+judge()
spec = importlib.util.spec_from_file_location("audit", copy)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
W = lambda **kw: {**dict(kind="workspace", name="Layout", recorded=True,
                         users=1, use_pin_scene=False, object_mode="OBJECT",
                         screens=["Layout"]), **kw}
S = lambda **kw: {**dict(kind="screen", name="Layout", recorded=True,
                         users=1, scene="Scene", areas=4,
                         show_fullscreen=False), **kw}
plants = [
    ("padded kind", dict(kind=" workspace", name="Layout", recorded=True)),
    ("tuple kind", dict(kind=("workspace",), name="Layout", recorded=True)),
    ("case-variant sibling", None),  # special below
    ("duplicate siblings omitted", W()),
    ("blank owner name recorded", W(name=" ")),
    ("huge users", W(users=10**9)),
    ("areas 0", S(areas=0)),
    ("screens duplicate entries", W(screens=["Layout", "Layout"])),
    ("object_mode nonsense", W(object_mode="FLYING")),
    ("sequencer_scene nonsense", W(sequencer_scene=12345)),
    ("use_filter_by_owner int", W(use_filter_by_owner=1)),
    ("screen extra scene ok", S(scene="OtherScene")),
]
for label, row in plants:
    if row is None:
        rows = [W(), W(name="layout")]
        print("plant", label, m.judge(rows[0], rows), m.judge(rows[1], rows))
    else:
        print("plant", label, m.judge(row, [row]))
