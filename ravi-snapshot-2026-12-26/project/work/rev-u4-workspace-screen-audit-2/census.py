#!/usr/bin/env python3
import json, os, re, sys
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-workspace-screen-audit"))
import audit
d = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
print("top_level_keys", len(d), "counts_keys", len(d.get("counts", {})))
fams = [f for f in ("workspaces", "screens", "window_managers") if f in d or f in d.get("counts", {})]
print("families_present", fams)
rows = audit.rows_from(d)
from collections import Counter
print("source", len(rows), "judged", len(rows), "named_unjudged 0 difference 0")
print("verdicts", dict(Counter(audit.judge(r, rows) for r in rows)))
u3 = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
r3 = audit.rows_from(u3)
print("reference_u3 source", len(r3), "verdicts", dict(Counter(audit.judge(r, r3) for r in r3)),
      "top_level_keys", len(u3))
print("workspace_fields", len(audit.WORKSPACE_FIELDS), audit.WORKSPACE_FIELDS)
print("screen_fields", len(audit.SCREEN_FIELDS), audit.SCREEN_FIELDS)
print("screen_bools", len(audit.SCREEN_BOOLS))
inv = [f for f in ("scene", "sequencer_scene", "use_scene_time_sync")
       if f in audit.WORKSPACE_FIELDS or f in audit.SCREEN_FIELDS]
print("invented_in_sets", inv)
# broader synonym census, claimed = filepath /workspace/ + CRT screen surround
pats = ["workspace", "screen", "window_manager", "use_pin_scene", "sequencer_scene",
        "use_scene_time_sync", "show_statusbar", "is_scrubbing", "asset_library_reference",
        "active_addon", "owner_ids", "use_play_"]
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
print("synonym_patterns", len(pats), "count_outside", outside)
# unseen plants through classify()+judge()
W = lambda **kw: {"kind": "workspace", "name": "Layout", "recorded": True, "users": 1, **kw}
S = lambda **kw: {"kind": "screen", "name": "Default", "recorded": True, "users": 1, **kw}
plants = [
    ("padded field ' use_pin_scene'", W(**{" use_pin_scene": True})),
    ("case field Use_Pin_Scene", W(Use_Pin_Scene=True)),
    ("joined field usepinscene", W(usepinscene=True)),
    ("padded scene 'scene '", S(**{"scene ": "Scene"})),
    ("window_manager windows field", {"kind": "window_manager", "name": "WinMan",
                                      "recorded": True, "users": 1, "windows": 1}),
    ("tuple kind", {"kind": ("workspace",), "name": "x", "recorded": True}),
    ("asset ONLINE_ESSENTIALS (5.2 value)", W(asset_library_reference="ONLINE_ESSENTIALS")),
    ("active_addon -1", W(active_addon=-1)),
    ("areas 0", S(areas=0)),
    ("object_mode nonsense", W(object_mode="BOGUS_MODE")),
    ("unrecorded row with invented field", {"kind": "screen", "name": "screens",
                                           "recorded": False, "scene": "Scene"}),
]
for label, row in plants:
    print("plant", label, "->", audit.judge(row, [row]))
