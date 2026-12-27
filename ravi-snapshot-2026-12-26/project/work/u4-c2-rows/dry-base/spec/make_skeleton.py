"""U4-SPEC-FILL skeleton generator (Dec 26 2026). Port of unit3-build/spec/make_skeleton.py to Unit 4.

Writes the Unit 4 GEN spec skeleton in the Unit 3 as-built format (unit3-build/spec after U3-SPEC-MERGE:
same layer files, same record shapes the kit consumes). Every value that must come from the accepted v3
evaluated dump is "TODO_DUMP:<where to read it>"; extract_spec_u4.py replaces them mechanically and
leaves only OWNED rows (named owner job in TODO-FILL.tsv). Rule text that is film-wide (arrow rules,
leader defaults, fade schema, sound sources) is copied from the Unit 3 as-built spec, never retyped.
Plain Python, no Blender. Run only before a fill (it overwrites the layer files):
    python3 unit4-build/spec/make_skeleton.py
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
U3 = os.path.join(ROOT, 'unit3-build', 'spec')
D = "unit4-build/dump/dump-v3.json"
K = "unit4-build/dump/keys-v3.json"
REF = "unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend"
def T(src): return "TODO_DUMP:" + src
def u3(f): return json.load(open(os.path.join(U3, f)))
STATUS = "skeleton (U4-SPEC-FILL, Dec 26 2026): fill every TODO_DUMP from the accepted v3 dump (1962 f); never from the 1908-frame inventory"

files = {}
files["INDEX.json"] = {
 "_status": STATUS,
 "order": ["render", "sets", "assets", "dictionary_rig", "layout", "anim", "look", "camera", "sound",
           "u4-hide-render", "fades", "arrows", "leaders", "boats_map", "photo", "intended-differences"],
 "new_layers_vs_u2": u3("INDEX.json")["new_layers_vs_u2"],
 "reference": {"blend": REF, "sha256": T("sha256 of the v3 blend at fill time"),
               "movie": "unit4-ravi-v2/deliver/Unit-04-Ravi-v3.mp4"},
 "inputs": T("full sha256 of every dump file + sound log read by extract_spec_u4.py"),
 "counts": {"objects": T(D + " len(objects)"), "kept": T("objects - deleted groups"),
            "groups": T("per-group counts (classify_u4_props.classify)"),
            "anim_channels": T(K), "static": T(K), "look": T(K), "decimated_channels": T("sparse_keys pass"),
            "hide_objects": T("u4-hide-render.json"), "always_visible": T("u4-hide-render.json"),
            "always_hidden": T("u4-hide-render.json"), "delta_objects": T(D)}}

r3 = u3("render.json")
files["render.json"] = {
 "_status": STATUS, "layer": 0, "preset": r3["preset"],
 "name": T(D + " scene.name"), "frame_start": 1, "frame_end": T(D + " frames[1] (1962; never the 1908 inventory)"),
 "fps": 30, "resolution": [1280, 720], "percent": 100, "view_transform": "Standard", "look": "None",
 "exposure": 0.0, "gamma": 1.0, "film_transparent": False, "motion_blur": False, "compositor": False,
 "view_layers": ["ViewLayer"],
 "v3_view_layers": T(D + " view_layers"), "v3_compositor": T(D + " scene.compositor"),
 "camera": T(D + " scene.camera"), "world": T(D + " world {name,color,use_nodes}"),
 "markers": T(D + " timeline_markers"), "v3_cycles": T(D + " cycles settings (record only)"),
 "scene_props": {"lead_frames": T(D + " scene custom props"), "unit": 4,
                 "preceding frames": T("Unit 1 1356 + Unit 2 2748 + Unit 3 4084")},
 "intended": "renderer: v3 two-view-layer compositor (Mix Fac constant 0) -> one view layer full Cycles kit preset (one production method film-wide)"}

s3 = u3("sets.json")
files["sets.json"] = {
 "_status": STATUS, "job": "U4-ASSETS", "library": s3["library"],
 "groups": {"rigged_assets": {"dictionary": T(D + " dictionary members == Unit 2 block")}, "rigid_movers": {}},
 "tray": {"top_z": T("evaluated tray interior floor (Unit 3 method)"), "how": T("measurement note")},
 "pending": s3["pending"],
 "grid": {"asset": "kit/assets/grid.blend", "how": s3["grid"]["how"],
          "instance": {"name": "Grid \u2022 size and history", "origin": T("spec-hub-fill.json hub point (U4-RIG-FILLS)"),
                       "size": T("median map-arrow length"), "appear": T(D + " eval presence"),
                       "leave": T(D + " eval presence"), "pulses": T(K + " Origin pin scale peaks"),
                       "reason": T("derivation note"), "z_axis": T("story order: does the GRID draw the Z axis"),
                       "z_axis_reason": T("narration line / scene object that introduces Z")}}}

a3 = u3("assets.json")
files["assets.json"] = {
 "_status": STATUS, "layer": 2, "library": "unit4-build/assets/u4_props.blend",
 "how": "extracted once from v3 in an admitted U4-ASSETS session (geometry, modifiers, materials, rest transforms; no actions); linked, never appended",
 "groups": T("unit4-build/assets/groups.json (U4-ASSETS contract, classify_u4_props.classify)"),
 "animated_root": T("unit4-build/assets/groups.json animated_root"), "procedural": [],
 "label_rescale": None,
 "desk_words": T(D + " desk-word FONT objects visible in any v3 frame?"),
 "unit3_props_carryover": T(D + " props visible f1 that leave early (carried in their u4_props groups)")}

files["dictionary_rig.json"] = {"_status": STATUS, "job": "U4-ASSETS", "asset": "kit/assets/dictionary.blend",
 "control_object": "DICT | controls", "present": T(D + " dictionary visible in any frame?"),
 "method": T("Unit 1/2 dictionary_rig definition reused if present"), "owners": T(K), "rig": T(K)}

files["layout.json"] = {"_status": STATUS, "layer": 3,
 "precision": "exact float32 stored values parsed from the .blend SDNA (loc/rot/size/delta/parent) -- Unit 2 method",
 "delta_objects": T(D), "objects": T(D + " per kept object {loc, rot, scale, parent, ...}"),
 "excluded_placement": "boats/pins/map arrows XY come from boats_map.json (P5a), never from v3 layout; B040 print from leaders.print (P5b)"}

files["anim.json"] = {"_status": STATUS, "layer": 4, "channels": T(K + " every animated channel, Unit 2 schema"),
 "static": T(K + " flat channels -> static values"), "rigs": [], "pending": [], "refused": u3("anim.json")["refused"]}

files["look.json"] = {"_status": STATUS, "layer": 5, "attr_contract": u3("look.json")["attr_contract"],
 "params": T(K + " material look channels")}

c3 = u3("camera.json")
files["camera.json"] = {"_status": STATUS, "layer": 6, "job": "U4-RIG-FILLS", "object": T(D + " scene.camera"),
 "data": T(D + " camera data"),
 "rig": dict({"method": c3["rig"].get("method", "Bezier dolly-track rails + Damped Track (Unit 2 U2-CAM-RIG pattern)"),
              "moves": T(K + " camera move frame ranges"), "keys": T(K)},
             **{k: T("U4-RIG-FILLS spec-camera-fill.json rig." + k) for k in
                ["controller", "prop", "start", "end", "look", "target", "track", "constraint", "rail_resolution",
                 "camera_rail", "aim_rail", "dolly_keys", "aim_remap_keys", "reframe_for_map_true_xy"]}),
 "proof": {"tol_px": 0.05, "worst_px": T("roundtrip"), "by": "U4-RIG-FILLS"}}

snd3 = u3("sound.json")
files["sound.json"] = {"_status": STATUS, "layer": 7, "strips": [],
 "mix": {"kit": "kit/audio.build_unit_audio",
         "score": "/home/hatch/workspace/projects/section-zero-blender/clean-music/units/u4-clean-bed.wav",
         "frames": T(D + " frames[1]; MUST equal the u4 clean bed length 3,139,200 samples = 1962 frames"),
         "takes": T("unit4-ravi-v2/work/audio/u4-v2.json v2 frames (B047 split in its silence)"),
         "score_offset": 0, "gain": T("v2 log gain 1.0"), "end_fade": "inclusive", "pauses": [],
         "shutter": [["/home/hatch/workspace/projects/section-zero-blender/clean-music/units/shutter-x0346.wav",
                      T(D + " Flash first full frame -> (frame-1)*1600 + 4843 (Cut 13 relation)")]],
         "proof": "T"},
 "_audio_sources": snd3["_audio_sources"].replace("u3-clean-bed", "u4-clean-bed").replace("v6 dump takes", "v2 log takes").replace("Unit 3", "Unit 4")}
files["sound.json"]["mix"]["proof"] = T("U4-COMPARE-GATE-AUDIO build_u4_audio sample proof")

files["u4-hide-render.json"] = {"_status": STATUS, "job": "U4-SPEC-FILL",
 "method": "Absent = keyed Constant hide_render (asset_place.add_presence), never scale ~0 (1e-4/1e-5)",
 "builder_call": "kit.asset_place.add_presence(obj, runs)  # CONSTANT hide_render keys",
 "objects": T(D + " per object presence runs (eval pres + world scale > 1e-3)"),
 "always_visible": T(D), "always_hidden": T(D), "intended_diff_frames": T("roundtrip")}

f3 = u3("fades.json")
files["fades.json"] = {"_status": STATUS, "schema": f3["schema"], "property": f3["property"], "layer": f3["layer"],
 "kit": f3["kit"], "groups": T(D + " v3 compositor Mix intervals classified (Fac constant 0 -> none)"),
 "no_gen_fade": T("classification")}

ar3 = u3("arrows.json")
files["arrows.json"] = {"_status": STATUS, "layer": "arrows", "patterns": ar3["patterns"],
 "kit": ar3["kit"], "rules": ar3["rules"],
 "history_axis": T("Unit 3 as-built B023 EARLIER/RECENT records (continued across the 3->4 join) + v3 lives"),
 "history_axis_placement": T("Unit 3 as-built placement (spec-hub-fill)"),
 "map_arrows": {"defaults": T("tray seat (Unit 3 as built)"), "items": T(D + " every boat arrow rig on the tray (12 Unit 3 boats + cutter)")},
 "arrow_children": [],
 "overlap_episodes": T("keep a shrink only where two heads overlap in WORLD space; Unit 3 static factors carried (canoe/kayak, houseboat/speedboat); cutter judged from world overlap"),
 "known_bad": ar3["known_bad"]}

l3 = u3("leaders.json")
files["leaders.json"] = {"_status": STATUS, "layer": "leaders", "patterns": l3["patterns"], "kit": l3["kit"],
 "defaults": l3["defaults"], "items": T(D + " Unit 3 leaders continuing at f1 (evaluated line geometry)"),
 "more_items": T(D + " other leader lines (B039 fine leaders) -- story-order decision U4-GEN-INPUTS item 5"),
 "print": {"id": "B040 photo print", "pattern": "P5b", "parent": "world (not camera)",
           "placement": T("U4-GEN-INPUTS decision (default tray rim nearest camera, Unit 3 precedent)"),
           "world_size": T(D + " Photo | paper dims x world scale at the hold"), "hold_frame": T(D),
           "camera_attached_ok": ["viewfinder corners", "flash"]},
 "known_bad": l3["known_bad"], "rules": l3["rules"]}

files["boats_map.json"] = {"_status": STATUS, "layer": "boats_map", "pattern": "P5a",
 "rule": u3("boats_map.json")["rule"],
 "boats": T("U4-RIG-FILLS spec-boats-map-fill.json (story values incl. cutter)"),
 "known_bad": u3("boats_map.json")["known_bad"]}

p3 = u3("photo.json")
files["photo.json"] = {"_note": "U4 photo (B040, chunk C2): re-exposed from the GEN scene and applied by kit/photo_apply.py after the C2 blend is built and checked (Unit 3 U3-PHOTO-APPLY pattern); the packed v3 image never shows. Owned by the C2 photo job; C1 never reads it.",
 "capture_frame": T("derive_capture_frame on the v3 shutter-blade motion (C2 photo job)"),
 "capture_source": T("C2 photo job probe log"), "exposure_dir": "work/u4-photo-reexpose",
 "images": p3["images"], "manifest": p3["manifest"], "material": "B040 | Photograph",
 "resolutions": p3["resolutions"], "surfaces": ["Photo | Full frame"]}

ids3 = {d["id"]: d for d in u3("intended-differences.json")["differences"]}
CARRY = ["axis-head-size-lift", "boat-head-lift", "tether-live-anchor", "thread-shadows-off", "map-true-xy",
         "print-world", "arrow-world-size", "workshop-sign-linked", "emphasis-on-word", "exit-shrink-14f",
         "text-face-constraint", "leader-rig-ends", "leader-only-when-needed"]
diffs = []
for i in CARRY:
    d = {k: v for k, v in ids3[i].items() if k not in ("span", "objects", "status", "filled_by", "removed_v6", "must_not_draw_gen")}
    d.update(status="carried from Unit 3 as built (U4-SPEC-FILL skeleton)", span=T(D + " lives of the objects"),
             objects=T(D))
    diffs.append(d)
diffs.append({"id": "z-axis-scene-drawn", "pattern": "story order: axis drawn only once the story introduces it",
              "status": "declared (U4-SPEC-FILL Dec 26 2026)",
              "what": "Unit 4 introduces the Z axis (B036 'We need a third number, pointing straight up from the tray'); the scene draws its own Z axis (Spindle | inlay + Arrowhead under B036 | Speed axis, at the hub) from the frame v3 draws it, so the kit hub grid declares z_axis false: a kit spindle would appear at grid appear (frame 1), before the narration introduces Z, and pop in at the 3->4 join",
              "span": T(D + " Spindle | inlay life"), "objects": ["GridZ | spindle"], "must_not_draw_gen": ["GridZ | spindle"],
              "proof": "compare: GridZ | spindle drawn on any GEN frame FAILs; Spindle | inlay first drawn frame equals v3",
              "known_bad": "grid z_axis true: spindle drawn from frame 1, 57 frames before the scene's own Z axis",
              "compare": "judged, never exempted"})
files["intended-differences.json"] = {
 "what": "Every intended difference between Unit 4 GEN spec and v3, as data. Round-trip/compare allow a difference only where listed, and JUDGE each listed span (Unit 2 compare lesson).",
 "_status": STATUS, "differences": diffs,
 "also_carried_not_counted": ["renderer: two-view-layer compositor -> full Cycles one view layer (render.json intended)",
                              "sign from linked workshop_set (sets.json)",
                              "hide_render presence instead of 1e-4 scale (u4-hide-render.json)", "fades via kit/fades.py (fades.json)"],
 "built_names": T("v3 name -> GEN name for kit-rebuilt objects (history heads, boat heads)"),
 "replaced_by": T("v3 grid parts -> kit grid instance")}

if __name__ == "__main__":
    for name, obj in files.items():
        with open(os.path.join(HERE, name), "w") as f:
            json.dump(obj, f, indent=1, ensure_ascii=False); f.write("\n")
    print("wrote", len(files), "files")
