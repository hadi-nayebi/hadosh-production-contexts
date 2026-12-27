"""U3-SPEC-SKELETON generator (Dec 25 2026). Writes the Unit 3 GEN spec skeleton in the
unit2-build/spec format. Every value that must come from the fresh v6 evaluated dump is the
string "TODO_DUMP:<where to read it>", so the post-U3-DUMP fill is mechanical and a forgotten
field is findable (check_skeleton.py enumerates them). Plain Python, no Blender."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
D = "unit3-build/dump/dump-v6.json"      # expected U3-DUMP output names (Unit 2 pattern)
K = "unit3-build/dump/keys-v6.json"
REF = "unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend"
def T(src): return "TODO_DUMP:" + src
STATUS = "skeleton (U3-SPEC-SKELETON, Dec 25 2026): fill every TODO_DUMP from the fresh v6 dump; never from pre-retime inventory frames"

files = {}
files["INDEX.json"] = {
 "_status": STATUS,
 "order": ["render","sets","assets","dictionary_rig","layout","anim","look","camera","sound",
           "u3-hide-render","fades","arrows","leaders","boats_map","intended-differences"],
 "new_layers_vs_u2": {"arrows": "P1/P2/P5c seat + world sizing", "leaders": "P3/P4 Stretch To leaders, shadow off",
                      "boats_map": "P5a story XY, no camera input",
                      "builder_support": "kit/build_unit.py has no layer for these yet; U3-KIT-STAGING stages the code (unit3-build/kit-staging/), merged into kit/ after the Unit 2 render frees"},
 "reference": {"blend": REF, "sha256": T("sha256 of the v6 blend at dump time"), "movie": "unit3-ravi-v3/deliver/Unit-03-Ravi-v6.mp4"},
 "inputs": {D: T("hash16 of dump-v6.json"), K: T("hash16 of keys-v6.json"),
            "unit3-build/spec/sets.json": T("hash16 after fill"),
            "unit1-final/work/snd/03/strips.json": T("hash16 at fill time")},
 "counts": {"objects": T(D+" len(objects); inventory dump said 1,619 (pre-retime file)"),
            "kept": T("objects - deleted groups"), "groups": T("per-group counts after classification"),
            "anim_channels": T(K), "static": T(K), "look": T(K), "decimated_channels": T("sparse_keys pass"),
            "hide_objects": T("u3-hide-render.json"), "always_visible": T("u3-hide-render.json"),
            "always_hidden": T("u3-hide-render.json"), "delta_objects": T(D),
            "fixes": ["axis-head-size-lift","boat-head-lift","tether-live-anchor","thread-shadows-off",
                      "map-true-xy","print-world","arrow-world-size"]}}

files["render.json"] = {
 "_status": STATUS, "layer": 0,
 "preset": "kit/render_preset.PRESET (Cycles, 3 samples, filter 1.5 Blackman-Harris)",
 "name": T(D+" scene.name (strips.json names it '03 \u2022 Plane and direction')"),
 "frame_start": 1, "frame_end": T(D+" scene.frame_end (delivered v6 movie 4,084 frames; strips.json score ends 4146 pre-retime)"),
 "fps": 30, "resolution": [1280, 720], "percent": 100, "view_transform": "Standard", "look": "None",
 "exposure": 0.0, "gamma": 1.0, "film_transparent": False, "motion_blur": False, "compositor": False,
 "view_layers": ["ViewLayer"],
 "v6_view_layers": T(D+" view_layers"), "v6_compositor": T(D+" scene.use_nodes (v6 = fast compositor over cached Cycles plates: divergent, replaced)"),
 "camera": T(D+" scene.camera"), "world": T(D+" world {name,color,use_nodes}"),
 "markers": T(D+" timeline_markers"), "v6_cycles": T(D+" cycles settings (record only)"),
 "scene_props": {"lead_frames": T(D+" scene custom props"), "unit": 3, "preceding frames": T("Unit 1 1356 + Unit 2 2748 = 4104; confirm against join")},
 "intended": "renderer: v6 fast compositor + cached plates -> one view layer full Cycles kit preset (one production method film-wide)"}

files["sets.json"] = {
 "_status": STATUS, "job": "U3-ASSETS",
 "library": {"collection": "Workshop set", "path": "kit/workshop_set.blend",
             "how": "link, never append; no override. LANGUAGE MODELS sign permanent from the linked set (Hadi: never disappears); verify sign visible in every workshop frame",
             "never_override": ["Window wash sun", "LANGUAGE MODELS sign (never hidden, never shrunk)"]},
 "groups": {"rigged_assets": {"dictionary": T(D+" is the dictionary in any Unit 3 frame? if yes copy unit2 sets.json dictionary block; else omit")},
            "rigid_movers": T(D+" do sign/tray move in Unit 3? (rest pose = Unit 2 last frame)")},
 "tray": {"top_z": T(D+" evaluated top z of Ceramic tray under the history axis AND under the boats (P2: audit 0.086 gives no dip; local plane differs)")},
 "pending": ["admitted Blender session: check_set.py verify list as unit2-build/SET-LINK.md"],
 "grid": {"asset": "kit/assets/grid.blend", "how": "one master grid instanced at the tray origin; per-grid timing/size (Hadi grid concept Dec 24)",
          "instance": {"name": "Grid \u2022 size and history", "origin": T(D+" world origin (audit: hub 0.000)"), "size": T(D), "appear": T(K), "leave": T(K), "pulses": T(K+" pulse keys + words")}}}

files["assets.json"] = {
 "_status": STATUS, "layer": 2, "library": "unit3-build/assets/u3_props.blend",
 "how": "extracted once from v6 in an admitted U3-ASSETS session (geometry, modifiers, materials, rest transforms; no actions, no cached plates); linked, never appended",
 "groups": T(D+" collections -> u3_props:<collection> {collection, members}"),
 "animated_root": T(D), "procedural": [],
 "label_rescale": T("census size / layout scale per Ink label, declared exactly (U2-LABEL-SIZES lesson)"),
 "desk_words": T(D+" desk words visible in any v6 frame? none -> Unit 2 block {job, decision: 'omit', library: 'kit/assets/desk_words.blend', how, words: {}}; else Unit 1 declaration (check_expect.desk_words_plan refuses a missing block)"),
 "unit2_props_carryover": T(D+" Unit 2 props/plaques present f1 that shrink away f72-96 pre-retime: link from unit2-build/assets/u2_props.blend, never re-extract")}

files["dictionary_rig.json"] = {"_status": STATUS, "job": "U3-ASSETS", "asset": "kit/assets/dictionary.blend",
 "control_object": "DICT | controls", "present": T(D+" dictionary visible in any frame?"),
 "method": "Unit 1/2 dictionary_rig definition reused if present; shot keys only DICT | controls", "owners": T(K), "rig": T(K)}

files["layout.json"] = {"_status": STATUS, "layer": 3,
 "precision": "exact float32 stored values parsed from the .blend SDNA (loc/rot/size/delta/parent) -- Unit 2 method",
 "delta_objects": T(D), "objects": T(D+" per kept object {loc, rot, scale, parent, ...}"),
 "excluded_placement": "boats/pins/map arrows XY come from boats_map.json (P5a), never from v6 layout; B033 print from leaders/print entry (P5b)"}

files["anim.json"] = {"_status": STATUS, "layer": 4, "channels": T(K+" every animated channel, Unit 2 channel schema"),
 "static": T(K+" flat channels -> static values"), "rigs": [], "pending": [],
 "refused": ["scale/rotation keys on any leader/tether/thread (P3)", "per-frame scale keys on arrow heads/shafts (P5c) except declared world-overlap episodes", "length/yaw keys on B035 Copper line (TETHER_FIX pattern)"]}

files["look.json"] = {"_status": STATUS, "layer": 5,
 "attr_contract": "Attribute node VIEW_LAYER reads property 'prop' (Unit 2 contract)", "params": T(K+" highlight/dim/tint/pulse channels (EARLIER/RECENT tint, SIZE pulses, pulse on 'both')")}

files["camera.json"] = {"_status": STATUS, "layer": 6, "job": "U3-CAM-RIG", "object": T(D+" scene.camera name"),
 "data": T(D+" camera data {name, lens, sensor, type, clip, shift, dof}"),
 "rig": {"method": "Bezier dolly-track rails + Damped Track (Unit 2 U2-CAM-RIG pattern)", "moves": [
   {"what": "tilt top-down -> 30 deg tray view", "frames": T(K+" (pre-retime 84-169)")},
   {"what": "camera rise", "frames": T(K+" (pre-retime 1314-1385)")}],
   "keys": T(K),
   **{k: T("U3-CAM-RIG fit from "+K+" camera channels (Unit 2 rig key '"+k+"')") for k in
      ["controller","prop","start","end","look","target","track","constraint","rail_resolution","camera_rail","aim_rail","dolly_keys","aim_remap_keys"]},
   "reframe_for_map_true_xy": T("after boats_map fill: check every boat in frame (P5a)")},
 "proof": {"tol_px": 0.05, "worst_px": T("roundtrip"), "by": "U3-CAM-RIG"}}

# U3-SPEC-SKELETON-3: clean bed + separate shutter (REV-U3-SPEC-SKELETON-2; clean-music/PLAN.md Files)
files["sound.json"] = json.load(open(os.path.join(HERE, "sound.json")))  # hand-maintained since round 3: the
# audio sources are authoritative choices (check_skeleton PATH_SOURCES / SOUND_RULES), not generated text

files["u3-hide-render.json"] = {"_status": STATUS, "job": "U3-SPEC",
 "method": "Absent = keyed Constant hide_render (asset_place.add_presence), never scale ~0 (1e-4/1e-5)",
 "builder_call": "kit.asset_place.add_presence(obj, runs)  # CONSTANT hide_render keys",
 "objects": T(D+" per object presence runs where evaluated world scale <= 1e-3"),
 "always_visible": T(D), "always_hidden": T(D), "intended_diff_frames": T("roundtrip")}

files["fades.json"] = {"_status": STATUS, "schema": "sz-fades/1", "property": "sz_fade", "layer": "fades",
 "kit": "kit/fades.py apply_spec / key_fade; sz_fade on the library reference (ensure_fade_property), never on override members",
 "groups": T(D+" v6 compositor Mix/dissolve intervals classified like unit2 fades18 (real fade / leftover / no visible change); leaders enter with mode=fade (P3)"),
 "no_gen_fade": T("classification")}

def arrow(i, sh="TODO"):
    # record shape = kit-staging arrow_seat.plan_arrow SPEC_KEYS exactly (unknown keys are refused by the builder)
    return {"id": i, "shaft_d": T(D+" rod diameter (audit 0.014)"), "length": T(D+" |end - start| of the rod+head"),
            "surface_z": T("sets.json tray.top_z under the history axis (fresh v6 dump)"), "clearance": 0.0,
            "head": "standard", "sizing": "world"}
files["arrows.json"] = {"_status": STATUS, "layer": "arrows", "patterns": ["P1","P2","P5c"],
 "kit": "kit-staging/arrow_seat.py + world_sizing.py (U3-KIT-STAGING) -> kit/arrows.py after Unit 2 render",
 "rules": {"head_dims": "arrows.head_dims(shaft_d, length): length 8.5 x shaft, base 0.80 x length, <=35% arrow length; computed by the builder, never literals",
           "seat": "lowest cone point >= surface top: lift rod+head so axis z = tray_z + base_r", "sizing": "world only; builder refuses 'camera'",
           "upgrade_gate": "kit/arrows.needs_upgrade gates any conversion; no blanket upgrade"},
 "history_axis": [arrow("B023 EARLIER"), arrow("B023 RECENT")],
 "history_axis_placement": {"B023 EARLIER": {"start": T(D), "end": T(D)}, "B023 RECENT": {"start": T(D), "end": T(D)},
                            "z": "axis z = surface_z + head_base_d/2 computed by plan_arrow (seat rule), never a literal"},
 "map_arrows": {"defaults": {"seat": {"surface": "tray", "clearance": 0.0}, "sizing": "world"},
                "items": T(D+" every Arrowhead*/rod on the tray (boats, canoe/kayak, houseboat/speedboat, three centre arrows)")},
 "overlap_episodes": T("keep a shrink only where two heads overlap in WORLD space (canoe/kayak x0.904, houseboat/speedboat x0.612 in v6; thinner-only heads = Hadi's call)"),
 "known_bad": {"B023 head": "v6 0.268 x 0.24 sunk ~0.10 u", "boat heads": "v6 dip 0.024 u", "scale channels": "v6 per-frame camera scale keys"}}

def leader(i, frm, to):
    return {"id": i, "from": {"obj": frm, "local": T(D)}, "to": {"obj": to, "local": T(D+" attach point in the word's local space")},
            "radius": 0.005, "colour": T(D), "shadow": False, "enter": {"frame": T(K), "frames": T(K), "mode": "fade"}}
files["leaders.json"] = {"_status": STATUS, "layer": "leaders", "patterns": ["P3","P4"],
 "kit": "kit-staging/leader_rig.py (empty A parented to source, empty B parented to target, kit cylinder + Stretch To volume NONE, visible_shadow False, kit fade)",
 "defaults": {"shadow": False, "constraint": "STRETCH_TO", "keys": "none (assert refuses scale/rotation/length keys)"},
 "items": [leader("B035 | Copper line", T(D+" speedboat pin/boat"), "Word | speedboat"),
           leader("Leader thread | houseboat", T(D+" houseboat"), T(D+" houseboat word")),
           leader("Leader thread | carrack", T(D+" carrack"), T(D+" carrack word"))],
 "more_items": T(D+" every other Leader*|Tether*|*line annotation object (inventory: canoe/kayak tethers f1700-1989 pre-retime): append each as a leader record to items"),
 "print": {"id": "B033 photo print", "pattern": "P5b", "parent": "world (not camera)",
           "placement": "tray rim nearest camera at the hold (default; WAITING ON HADI: final placement, shown in preview)",
           "world_size": T("256x144 px at the hold frame -> W x H from depth/focal"), "hold_frame": T(K),
           "camera_attached_ok": ["viewfinder corners", "flash"]},
 "known_bad": {"B035": "v6 end hard-coded (0.517,-1.382), 0.24 u off the word at f3757 pre-retime", "threads": "v6 carrack/houseboat visible_shadow True"}}

files["boats_map.json"] = {"_status": STATUS, "layer": "boats_map", "pattern": "P5a",
 "rule": "XY = angle x length on the tray plane from story values; no camera input (AST/import check); radial() deleted",
 "boats": T("story values per boat {boat, angle_deg, length}: start from c1 true-map XY positions, re-derived from story (equal where the story says equal)"),
 "known_bad": "v6 maproom.radial() camera-compensated XY"}

def diff(i, pat, what, span, proof, kb):
    return {"id": i, "pattern": pat, "status": "declared (skeleton)", "what": what,
            "span": T(span), "objects": T(D), "proof": proof, "known_bad": kb, "compare": "judged, never exempted"}
files["intended-differences.json"] = {
 "what": "Every intended difference between Unit 3 GEN spec and v6, as data. Round-trip/compare allow a difference only where listed, and JUDGE each listed span (Unit 2 compare lesson).",
 "_status": STATUS,
 "differences": [
  diff("axis-head-size-lift","P1","EARLIER/RECENT heads built once from head_dims; whole arrow lifted to tray_z+base_r",
       "history axis life (pre-retime f~560-end)","per frame cone min z - tray z >= -1e-4; head length/shaft = 8.5 +-2%","v6 0.268x0.24 head sunk ~0.10 u fails both"),
  diff("boat-head-lift","P2","every map arrow seated: axis z = tray_z + own base_r (rod+head together)",
       "each map arrow life","min z >= tray every frame for every Arrowhead* on the tray","v6 dips 0.024 u"),
  diff("tether-live-anchor","P3","B035 copper line and houseboat leader end follow their words via Stretch To, no keys",
       "B035 life incl. word slide (pre-retime f3748-3893)","per frame |line end - word attach point| <= 1e-4","v6 0.24 u off at f3757 pre-retime"),
  diff("thread-shadows-off","P4","visible_shadow False on every leader/tether/thread annotation",
       "whole unit","dump visible_shadow false for every leader; preview shows no second line by carrack thread","v6 carrack/houseboat True"),
  diff("map-true-xy","P5a","boat/pin/arrow XY from story values, no camera compensation; camera may reframe",
       "whole map (boats placed onward)","builder placement has no camera input; story-equal arrows equal world length +-1e-4","v6 radial() XY"),
  diff("print-world","P5b","B033 print is a world object at a fixed spot (default tray rim), same on-screen size at the hold",
       "print life from B033 photo","print not parented to camera; on-screen box at hold ~256x144 px","v6 print parented to camera at depth 4"),
  diff("arrow-world-size","P5c","all arrows fixed world sizes; no per-frame camera-derived scale",
       "every arrow life","zero animated scale channels on heads/shafts except declared world-overlap episodes; world dims constant","v6 per-frame scale channels"),
 ],
 "also_carried_not_counted": ["renderer: fast compositor -> full Cycles (render.json intended)", "sign from linked workshop_set (sets.json)",
   "hide_render presence instead of 1e-4 scale (u3-hide-render.json)", "fades via kit/fades.py (fades.json)"]}

for name, obj in files.items():
    with open(os.path.join(HERE, name), "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False); f.write("\n")
print("wrote", len(files), "files")
