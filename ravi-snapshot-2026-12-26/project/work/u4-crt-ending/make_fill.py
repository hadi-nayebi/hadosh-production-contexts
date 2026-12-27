#!/usr/bin/env python3
"""U4-CRT-ENDING fill generator. Reads live spec (read-only) + Unit 5 opening
spec, writes unit4-build/spec-rows-crt-ending-fill.json. Live spec untouched.

Design (measured, see check_crt_ending.py census):
- Current rush f1842-1962 already centres B048 Interior centre
  (= Unit 5 'Amber - CRT phosphor' world loc) from ~f1910, straight final
  segment, but ends still moving (step 0.0565 u/f) and no amber point object
  exists in Unit 4 (phosphor shown 1865-1949, interior 1950-1962, centre empty).
- Fill: (1) re-ease dolly_keys tail f1931-1962 (cubic Hermite, value+velocity
  matched at f1930, velocity 0 at f1962, same end pose/rails/aim/DOF);
  (2) add the SAME amber object Unit 5 opens with (ball mesh, Glass object
  emission, colour, scale 0.0105) at B048 Interior centre, parented to
  CRT | glass at Interior's local loc, drawn 1950-1962 with Interior,
  scale growing 0.35x->1x of 0.0105 f1950-1962 (grow-from-dot, no pop);
  final apparent diameter matches Unit 5 f1 (same scale, dist 1.015 vs 0.958).
"""
import copy
import json
import os

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EASE_START = 1930
END = 1962
AMBER = "Amber • CRT phosphor"
AMBER_SCALE = 0.0105
GROW_START_SCALE = AMBER_SCALE * 0.35


def load(p):
    with open(os.path.join(PROJ, p)) as f:
        return json.load(f)


def hermite_dolly(dk, start=EASE_START, end=END):
    """New dolly values for frames start+1..end: cubic Hermite matching
    value and per-frame velocity at start, value 1 and velocity 0 at end."""
    d0 = dk[float(start)]
    m0 = dk[float(start)] - dk[float(start - 1)]
    T = end - start
    out = {}
    for f in range(start + 1, end + 1):
        u = (f - start) / T
        out[f] = ((2 * u**3 - 3 * u**2 + 1) * d0
                  + (u**3 - 2 * u**2 + u) * T * m0
                  + (-2 * u**3 + 3 * u**2) * 1.0)
    out[end] = 1.0
    return out


def key(frame, value):
    return {"co": [float(frame), value],
            "hl": [frame - 1 / 3, value], "hr": [frame + 1 / 3, value],
            "ipo": "LINEAR", "h1": "FREE", "h2": "FREE"}


def build_fill():
    cam = load("unit4-build/spec/camera.json")
    dk = {k["co"][0]: k["co"][1] for k in cam["rig"]["dolly_keys"]}
    new_dolly = hermite_dolly(dk)
    dolly_keys = [key(f, new_dolly[f]) for f in range(EASE_START + 1, END + 1)]

    lay4 = load("unit4-build/spec/layout.json")["objects"]
    interior = lay4["B048 | Interior"]
    amber5 = load("unit5-build/spec/layout.json")["objects"][AMBER]
    amber_layout = copy.deepcopy(amber5)
    amber_layout.update({
        "group": "u4_props:B048  •  Inside the computer",
        "collection": "B048  •  Inside the computer",
        "parent": "CRT | glass",
        "loc": list(interior["loc"]),          # same local loc as Interior -> same world centre
        "rot_euler": [0.0, 0.0, 0.0],
        "rot_mode": "XYZ",
        "scale": [AMBER_SCALE] * 3,
        "hide_render": True,
        "hide_viewport": True,
        "visible": False,
        "custom_props": {"background": "True", "lesson": "4",
                         "continuity": "same amber point Unit 5 opens with (Amber - CRT phosphor)"},
    })
    amber_layout.pop("rot_quaternion", None)
    amber_layout.pop("label_kit", None)

    scale_channels = []
    for idx in range(3):
        scale_channels.append({
            "action": "Amber • CRT phosphor | U4 ending",
            "owner_kind": "OBJECT", "owner": AMBER, "data": None,
            "path": "scale", "index": idx, "extend": "CONSTANT",
            "source": "U4-CRT-ENDING", "fix": "CRT-ENDING",
            "keys": [
                {"co": [1950.0, GROW_START_SCALE],
                 "hl": [1949.6666666666667, GROW_START_SCALE],
                 "hr": [1954.0, GROW_START_SCALE + (AMBER_SCALE - GROW_START_SCALE) / 3],
                 "ipo": "BEZIER", "h1": "FREE", "h2": "FREE"},
                {"co": [1962.0, AMBER_SCALE],
                 "hl": [1958.0, AMBER_SCALE - (AMBER_SCALE - GROW_START_SCALE) / 3],
                 "hr": [1962.3333333333333, AMBER_SCALE],
                 "ipo": "BEZIER", "h1": "FREE", "h2": "FREE"},
            ]})

    fill = {
        "job": "U4-CRT-ENDING",
        "basis": "1962-frame build basis (retimed delivery 1950, pauses [[119,-9],[1290,-3]] unchanged; ending frames shift -12 in delivery)",
        "status": "prepared on spec copy; live unit4-build/spec/ untouched (C2 rendering); application owner U4-GEN-C3",
        "rows": ["CRT-ENDING"],
        "apply": {
            "schema": "entries[]; reference applier work/u4-crt-ending/check_crt_ending.py apply_fill(spec_dir, fill)",
            "order": "after DOF fill (dof_settings untouched by this fill); before C3 build/draft",
            "library_requirement_owner": "U4-GEN-C3",
        },
        "values": {
            "ease_start_frame": EASE_START,
            "end_frame": END,
            "amber_object": AMBER,
            "amber_world_centre_source": "B048 | Interior world loc = unit5-build Amber loc (measured in check log)",
            "amber_scale_final": AMBER_SCALE,
            "amber_scale_1950": GROW_START_SCALE,
            "amber_runs": [[1950, 1962]],
            "dof": "untouched; flag: dof_settings focus distance 4.0 / f-stop 64 from f1893, final amber distance 1.015 - sharp at f/64, no change needed; if DOF route switches focus to aim, aim target is far beyond the amber point",
        },
        "entries": [
            {"row": "CRT-ENDING", "target": "spec/camera.json", "op": "replace_dolly_tail",
             "select": {"path": "rig.dolly_keys", "from_frame": EASE_START + 1, "to_frame": END},
             "anchor_frame": EASE_START,
             "value": dolly_keys,
             "was": [key(f, dk[float(f)]) for f in range(EASE_START + 1, END + 1)]},
            {"row": "CRT-ENDING", "target": "spec/layout.json", "op": "add_object",
             "select": {"owner": AMBER}, "value": amber_layout},
            {"row": "CRT-ENDING", "target": "spec/assets.json", "op": "add_group_member",
             "select": {"group": "u4_props:B048  •  Inside the computer", "member": AMBER},
             "value": AMBER},
            {"row": "CRT-ENDING", "target": "spec/u4-hide-render.json", "op": "add_runs",
             "select": {"owner": AMBER},
             "value": {"runs": [[1950, 1962]],
                       "group": "u4_props:B048  •  Inside the computer"}},
            {"row": "CRT-ENDING", "target": "spec/anim.json", "op": "add_channels",
             "select": {"owner": AMBER, "path": "scale"}, "value": scale_channels},
            {"row": "CRT-ENDING", "target": "spec/intended-differences.json",
             "op": "add_difference",
             "value": {
                 "id": "crt-ending-amber-point",
                 "pattern": "CRT-ENDING",
                 "what": "Unit ends flying into CRT amber point: dolly tail f1931-1962 re-eased to rest at same end pose; Unit 5 amber object added at B048 Interior centre, drawn 1950-1962 growing to Unit 5 opening scale",
                 "proof": "work/u4-crt-ending/check_crt_ending.py: per-frame camera step/rotation, amber projection centre (640,360) and diameter vs Unit 5 f1, census diff declared paths only",
                 "known_bad": "camera still moving at f1962 (step 0.0565 u/f); centre empty at final frame; amber off-centre or diameter far from Unit 5 f1",
                 "compare": "judged, never exempted",
                 "status": "U4-CRT-ENDING (Hadi Dec 26 2026 18:38)",
                 "span": "1931-1962",
                 "objects": [AMBER, "Camera | Wide → Tray"]}},
            {"row": "CRT-ENDING", "target": None, "op": "requirement",
             "value": ("owner U4-GEN-C3: add object 'Amber • CRT phosphor' to "
                       "unit4-build/assets/u4_props.blend collection 'U4 | B048  •  Inside the computer' "
                       "reusing Unit 5 definition (mesh 'ball', material 'Glass • object emission', "
                       "object colour [1, 0.630757153, 0.346704066, 1]) from "
                       "unit5-build/assets/u5_props.blend / unit5-build/spec/layout.json, so the same "
                       "amber point matures across the join; verify on stills f1950/f1962 + Unit 5 f1 "
                       "(centre, diameter, glow/projection spot interaction) at application")},
        ],
    }
    return fill


if __name__ == "__main__":
    fill = build_fill()
    out = os.path.join(PROJ, "unit4-build/spec-rows-crt-ending-fill.json")
    with open(out, "w") as f:
        json.dump(fill, f, indent=1)
    print("wrote", out, "entries", len(fill["entries"]))
