#!/usr/bin/env python3
"""Build the E2 flock test film (tests/flock): spoken words become birds, a topological murmuration
over the delivered U1 dusk plates, the flock forms "3.2 quadrillion", then releases along the tangent.

Not part of the film. Values cite STANDARDS rule IDs or the motion-graphics-explainer skill section.
Run: python3 tests/flock/build.py  (writes unit.json, copy.json, video.json beside this file)
"""
import json, copy, pathlib

HERE = pathlib.Path(__file__).parent
IMG = "../../units/01-scale/assets/img/"
DUR = 13.0

video = json.loads((HERE.parent / "depth" / "video.json").read_text())
video["title"] = "Bird-agent test (E2, skill section 6, Hadi P16)"
video["_about"] = "Test film for bird agents, built from the delivered Unit 1 plates and starling strip. Not part of the film."
video["easings"] = json.loads((HERE.parent.parent / "video.json").read_text())["easings"]
video["units"] = [{"id": "flock-test", "src": "unit.json"}]
video["palette"]["textWarm"] = "#F4EFE6"   # PLAN 1.1 warm white

copy_deck = {"agent": "Both bids compared.", "number": "3.2 quadrillion"}

assets = {k: {"src": IMG + k + ".png", "kind": "image"} for k in
          ["U1-sky-dusk", "U1-clouds", "U1-skyline-far", "U1-skyline-mid", "U1-starling-sheet"]}

def plate(id_, asset, at, size, d, z, why, tracks=None):
    n = {"id": id_, "type": "image", "space": "world", "time": [0, DUR], "asset": asset, "at": at, "size": size,
         "depth": {"d": d, "_why": why}, "z": z}
    if tracks: n["tracks"] = tracks
    return n

# Depth bands: near birds larger, faster parallax; far birds smaller and fainter (I8: relative scale,
# atmospheric perspective, parallax). Size is the sprite frame width in u; the body spans ~80% of it.
bands = [
    {"share": 0.20, "size": 1.35, "alpha": 0.95, "parallax": 1.15, "_why": "near: larger, faster under camera moves (I8 parallax, relative scale)"},
    {"share": 0.55, "size": 1.00, "alpha": 0.92, "parallax": 1.00},
    {"share": 0.25, "size": 0.65, "alpha": 0.62, "parallax": 0.85, "_why": "far: smaller and hazed toward the sky (I8 atmospheric perspective)"},
]

N_WORD, N_SKY = 420, 1380
FORM = 5.2   # flock starts forming the number (in the film: at "three point two", PLAN 1.7)
HOLD_END = 9.4

flight = {"minSpeed": 70, "maxSpeed": 200, "turnRate": 4.0,
          "_why": "flight envelope: starlings cruise at 10-20 m/s and never hover, so agents keep a speed band and a turn-rate limit (skill section 6)"}

swarm = {
    "id": "birds", "type": "swarm", "space": "world", "time": [0, DUR], "seed": 4417, "step": 1 / 60,
    "populations": [
        {"id": "word", "count": N_WORD, "colors": ["black"], "weights": [1], "size": [10, 13], "shape": "sprite",
         "sprite": {"asset": "U1-starling-sheet", "frames": 8, "flapHz": [2.6, 3.4], "glideFrame": 2, "glide": {"share": 0.25, "period": 2.4}},
         "depthBands": [{"share": 1.0, "size": 1.0, "alpha": 0.95, "parallax": 1.0}]},
        {"id": "sky", "count": N_SKY, "colors": ["black"], "weights": [1], "size": [10, 13], "shape": "sprite",
         "sprite": {"asset": "U1-starling-sheet", "frames": 8, "flapHz": [2.6, 3.4], "glideFrame": 2, "glide": {"share": 0.3, "period": 2.4}},
         "depthBands": bands},
    ],
    "sources": [
        {"id": "src-word", "population": "word", "kind": "textPixels", "textNode": "agent-line", "sample": 1.6,
         "charDelay": "none", "birth": [1.43, 1.95], "velocity": [40, 80],
         "_why": "the spoken words break into birds (Hadi P16: the spoken tokens become the flock)"},
        {"id": "src-sky", "population": "sky", "kind": "edges", "birth": [0.0, 1.6], "speed": [110, 170],
         "ribbons": [{"from": [-60, 150], "dir": [1, 0.1], "width": 90}, {"from": [1060, 120], "dir": [-1, 0.15], "width": 90},
                     {"from": [300, -50], "dir": [0.4, 1], "width": 80}]},
    ],
    "render": {"headingRate": 7, "headingMinSpeed": 25, "breathe": {"radius": 1.5, "period": [1.6, 2.6]},
               "_why": "1.5 u living jitter after arrival (PLAN 1.7, skill section 6); heading eases to the velocity"},
    "phases": [
        {"id": "murmur", "time": [0, FORM], "members": {"population": "all"},
         "forces": {"flock": {"topo": 7, "sep": [5, 0.5], "ali": [0, 2.4], "coh": [0, 1.8],
                              "_why": "topological 7 neighbours (Ballerini et al. 2008, skill section 6); separation stays metric"},
                    "noise": {"scale": 0.005, "strength": 26, "drift": 0.2},
                    "attract": {"lissajous": {"center": [500, 190], "amp": [230, 55], "period": 7.5, "phase": 0}, "strength": 240},
                    "contain": {"rect": [-40, -20, 1080, 420], "strength": 120}, **flight}},
        {"id": "form-number", "time": [FORM, HOLD_END], "members": {"population": "all"},
         "forces": {"seek": {"targets": {"text": {"copy": "number", "font": "display", "size": 130, "at": [500, 205], "sample": 2.2}},
                             "assign": "nearest", "delayBy": "distance", "delayRange": [0, 0.9],
                             "arrive": {"maxSpeed": 420, "slowRadius": 45, "k": 42, "damping": 9}},
                    "noise": {"scale": 0.02, "strength": 5, "drift": 0.3},
                    "_why": "staggered arrival by distance with damped springs (skill section 6); 130 u glyphs, about 820 u wide (PLAN 1.7, I2)"}},
        {"id": "release", "time": [HOLD_END, DUR], "members": {"population": "all"},
         "forces": {"impulse": {"at": HOLD_END + 0.02, "from": [500, 205], "speed": [90, 170], "mode": "tangent", "direction": 1, "outward": 0.3,
                                "_why": "release along the shape's tangent, not straight outward (skill section 6)"},
                    "flock": {"topo": 7, "sep": [5, 0.5], "ali": [0, 2.4], "coh": [0, 1.8]},
                    "noise": {"scale": 0.005, "strength": 24, "drift": 0.2},
                    "attract": {"lissajous": {"center": [520, 200], "amp": [200, 50], "period": 8.0, "phase": 1.2}, "strength": 240},
                    "contain": {"rect": [-40, -20, 1080, 420], "strength": 120}, **flight}},
    ],
}

agent_line = {"id": "agent-line", "type": "text", "copy": "agent", "font": "display", "size": 36, "tier": "T1",
              "_rule": "T1 (36 u default)", "color": "textWarm", "align": "center", "space": "world", "z": 8,
              "at": [500, 300], "time": [0.2, 2.0], "style": {"filter": "drop-shadow(0px 1px 3px rgba(0,0,0,0.75))"},
              "_why": "the word drops below the readable threshold before the first bird leaves it (I3)",
              "tracks": {"opacity": [[0.2, 0], [0.6, 1, "enter"], [1.3, 1], [1.42, 0.45, "exit"], [1.8, 0, "exit"]],
                         "y": [[0.2, 8], [0.6, 0, "enter"], [2.0, -6, "linear"]]}}

unit = {
    "id": "flock-test", "title": "Bird-agent test", "duration": DUR, "copy": "copy.json", "assets": assets, "cues": {},
    "camera": {"x": [[0, 500], [DUR, 518, "inout"]], "y": [[0, 281.25]], "zoom": [[0, 1.0]], "focus": [[0, 1]],
               "_why": "slow 18 u pan on parallax layers (PLAN 1.7); still enough to read the number (skill section 5)"},
    "audio": [],
    "scenes": [{"id": "dusk-sky", "time": [0, DUR], "nodes": [
        plate("sky", "U1-sky-dusk", [-60, -40], [1120, 630], 8, 0, "farthest plate"),
        plate("clouds", "U1-clouds", [-420, -30], [1400, 486.1], 6, 1, "ambient drift", {"x": [[0, -3], [DUR, -30, "linear"]], "opacity": [[0, 0.8]]}),
        plate("skyline-far", "U1-skyline-far", [-100, 352], [1200, 250], 4, 2, "far towers, hazed"),
        plate("skyline-mid", "U1-skyline-mid", [-100, 392], [1200, 333.3], 2.5, 3, "mid towers"),
        agent_line,
        {**swarm, "z": 6},
    ]}],
}

(HERE / "copy.json").write_text(json.dumps(copy_deck, indent=1, ensure_ascii=False) + "\n")
(HERE / "unit.json").write_text(json.dumps(unit, indent=1, ensure_ascii=False) + "\n")
(HERE / "video.json").write_text(json.dumps(video, indent=1, ensure_ascii=False) + "\n")
print("wrote tests/flock (", N_WORD + N_SKY, "birds,", DUR, "s )")
