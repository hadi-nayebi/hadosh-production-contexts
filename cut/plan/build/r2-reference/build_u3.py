#!/usr/bin/env python3
"""Authoring aid (not in the branch): writes Unit 3 unit.json. The JSON is the record."""
import json
T = lambda x: round(x, 3)
M = "../../assets/audio/narration/master.wav"
N = "../../assets/audio/narration/"
audio = [
  {"id": "L18", "asset": M, "at": 0.94, "from": 80.7, "to": 88.193, "gain_dB": 0, "fadeIn": 0.01, "fadeOut": 0.02, "bus": "voice"},
  {"id": "L19", "asset": M, "at": 8.873, "from": 88.473, "to": 95.167, "gain_dB": 0, "fadeIn": 0.01, "fadeOut": 0.02, "bus": "voice"},
  {"id": "L20", "asset": N + "L20.wav", "at": 15.9, "gain_dB": 0, "bus": "voice"},
  {"id": "L21", "asset": M, "at": 19.818, "from": 100.978, "to": 105.349, "gain_dB": 0, "fadeIn": 0.01, "fadeOut": 0.02, "bus": "voice"},
  {"id": "L22", "asset": N + "L22.wav", "at": 24.5, "gain_dB": 0, "bus": "voice"},
  {"id": "L23", "asset": N + "L23.wav", "at": 29.9, "gain_dB": 0, "bus": "voice"},
  {"id": "fx", "asset": "assets/audio/fx.wav", "at": 0, "gain_dB": -12, "bus": "fx"},
  {"id": "music", "asset": "assets/audio/music.wav", "at": 0, "gain_dB": -24, "bus": "music"}]
duck = [{"bus": "music", "under": "voice", "depth_dB": -12, "attack": 0.08, "release": 0.6, "threshold_dB": -40}]
cues = {"land": 0.6, "L18": 1.4, "L18.trail": 3.26, "L18.title": 6.66, "L18.end": 8.14, "L19": 8.9, "L19.grail": 14.3, "L19.end": 15.28,
        "L20": 16.18, "L20.patterns": 18.4, "L20.end": 19.53, "L21": 20.1, "L21.end": 24.02, "L22": 24.79, "L22.weigh": 25.3, "L22.predict": 28.4, "L22.end": 29.3,
        "L23": 30.16, "L23.rest": 31.8, "L23.end": 34.76, "end": 37.4,
        "_note": "Word cues .trail/.title from the master pause map; .grail/.patterns/.weigh/.predict estimated; confirm by listening."}
words_q = [("What", 1.4), ("set", 1.66), ("this", 1.86), ("in", 2.06), ("motion?", 2.24)]
camera = {"x": [[0, 500], [20.1, 500], [20.8, 240, "inout"], [22.4, 240], [23.0, 500, "inout"], [37.4, 500]],
          "y": [[0, 281], [20.1, 281], [20.8, 170, "inout"], [22.4, 170], [23.0, 281, "inout"], [37.4, 281]],
          "zoom": [[0, 1.15], [1.2, 1.0, "out"], [6.5, 1.0], [7.4, 1.12, "inout"], [8.2, 1.0, "inout"], [16.0, 1.0], [16.8, 1.15, "inout"], [20.1, 1.15], [20.8, 1.4, "inout"], [22.4, 1.4], [23.0, 1.1, "inout"], [30.2, 1.1], [31.0, 1.2, "inout"], [31.8, 1.2]]}
SHADOW = {"filter": "drop-shadow(4px 6px 8px rgba(0,0,0,0.35))"}
STEP = {"fps": 12, "jitter": 0.3, "seed": 3302}
def text(id, copy, font, size, color, at, time, align="center", reveal=None, opacity=None, **kw):
    n = {"id": id, "type": "text", "space": "world", "copy": copy, "font": font, "size": size, "color": color, "at": at, "align": align, "time": time}
    if reveal: n["reveal"] = reveal
    if opacity: n["tracks"] = {"opacity": opacity}
    n.update(kw); return n
WORDS = {"mode": "words", "stagger": 0.07, "dur": 0.5, "rise": 1.0, "blur": 0, "mask": True, "ease": "outQuint"}
TILE_STYLE = {"tile": {"fill": "paper", "fillPattern": "paperTex"}, "tile-edge": {"stroke": "#bfb39a", "strokeWidth": 0.8}}
def tw(word): return T(18 + 7.8 * len(word))
def row(words, cx, gap=8):
    ws = [tw(w) for w in words]; total = sum(ws) + gap * (len(ws) - 1); x = cx - total / 2; out = []
    for w in ws: out.append((T(x + w / 2), w)); x += w + gap
    return out
def tile(id, copyref, center, w, time, tracks, font="type", size=14, color="#2a2118"):
    cx, cy = center
    return {"id": id, "type": "group", "space": "world", "time": time, "at": [cx, cy], "origin": [cx, cy], "style": SHADOW, "tracks": tracks, "children": [
      {"id": id + "-paper", "type": "svg", "space": "world", "asset": "tile", "at": [T(cx - w / 2), T(cy - 13)], "size": [w, 26], "time": time, "classStyle": TILE_STYLE},
      text(id + "-word", copyref, font, size, color, [cx, cy], time)]}

# ---- sand swarm ----
swarm = {"id": "sand", "type": "swarm", "space": "world", "time": [0, 37.4], "seed": 3303, "step": 1 / 120,
  "populations": [{"id": "grains", "count": 2600, "colors": ["sand0", "sand1"], "weights": [0.55, 0.45], "size": [1.5, 2.5], "shape": "grain", "halo": None,
                   "shadow": {"offset": [0.8, 1.2], "alpha": 0.35}, "depthBands": [{"share": 1, "size": 1, "alpha": 1, "parallax": 1}]},
                  {"id": "ink", "count": 4000, "space": "frame", "colors": ["cream", "amber"], "weights": [0.6, 0.4], "size": 1.2, "halo": {"radius": 3.5, "alpha": 0.25}, "blend": "lighter",
                   "depthBands": [{"share": 1, "size": 1, "alpha": 0.9, "parallax": 1}]}],
  "hero": {"population": "grains", "index": 0, "size": 2.6, "coreColor": "white", "haloColor": "amber", "haloRadius": 6, "source": {"fall": {"from": [500, -40], "to": [500, 300], "time": [0, 0.6], "ease": "in"}}},
  "sources": [{"id": "drifts", "population": "grains", "range": [1, 2600], "kind": "field", "at": 0, "field": {"rect": [40, 60, 920, 440], "noiseScale": 0.008, "threshold": 0.15, "seed": 3304}},
              {"id": "shelves", "population": "ink", "range": [0, 4000], "kind": "annulus", "center": [500, 281], "radius": [140, 560], "birth": [32.3, 34.2], "velocity": [0, 10]}],
  "render": {"streak": 0.0, "blend": "source-over", "step": STEP, "breathe": {"radius": 0.0, "period": [2, 3]}},
  "phases": [
    {"id": "settle", "time": [0, 1.4], "members": {"population": "grains"}, "forces": {"damping": 8, "maxSpeed": 0}},
    {"id": "puff", "time": [0.6, 1.2], "members": {"population": "grains", "near": {"point": [500, 300], "radius": 24, "max": 12}}, "forces": {"impulse": {"from": [500, 300], "speed": [30, 60], "at": 0.6}, "damping": 6}},
    {"id": "question", "time": [1.4, 3.0], "members": {"population": "grains", "range": [1, 2300]},
     "forces": {"seek": {"targets": {"text": {"copy": "question", "font": "serifBold", "size": 48, "at": [500, 250], "sample": 1.25, "wordTimes": [w[1] for w in words_q]}}, "assign": "nearest",
                         "arrive": {"maxSpeed": 420, "slowRadius": 20, "k": 70, "damping": 12}}, "vibrate": {"amp": 0.6, "hz": 30}}},
    {"id": "hero-question-dot", "time": [2.24, 3.0], "members": {"hero": True}, "forces": {"seek": {"targets": {"textChar": {"copy": "question", "font": "serifBold", "size": 48, "at": [500, 250], "char": "last", "part": "dot"}}, "arrive": {"maxSpeed": 300, "slowRadius": 10, "k": 70, "damping": 12}}}},
    {"id": "gust", "time": [3.0, 3.9], "members": {"population": "grains", "range": [1, 2600]}, "forces": {"wind": {"dir": [1, -0.15], "strength": 900, "turbulence": {"scale": 0.02, "strength": 220}, "front": {"x": [[3.0, -50], [3.6, 1100, "linear"]]}}, "damping": 0.2}},
    {"id": "trail", "time": [3.5, 5.4], "members": {"population": "grains", "range": [2301, 2361]}, "forces": {"seek": {"targets": {"line": {"from": [500, 300], "to": [180, 120], "spread": 1.5, "dotted": 6}}, "assign": "orderX", "arrive": {"maxSpeed": 300, "slowRadius": 10, "k": 60, "damping": 12}}}},
    {"id": "hero-roll", "time": [3.5, 5.0], "members": {"hero": True}, "forces": {"path": {"points": [[500, 266], [500, 300], [180, 120]], "times": [3.5, 3.8, 5.0], "ease": "inout"}}},
    {"id": "hero-in-paper", "time": [5.0, 16.0], "members": {"hero": True}, "forces": {"attach": {"node": "paper", "offset": [0, 0], "hidden": [5.2, 16.0]}}},
    {"id": "hero-blank", "time": [17.6, 30.2], "members": {"hero": True},
     "forces": {"attach": {"node": "slot", "offset": [0, 0], "glow": {"radius": 14, "color": "amber", "alpha": 0.5}, "except": [27.0, 27.8]},
                "path": {"time": [27.0, 27.8], "followPathNode": "thread-bread", "from": 1, "to": 0, "ease": "inout"}}},
    {"id": "hero-core", "time": [30.8, 37.4], "members": {"hero": True}, "forces": {"attach": {"node": "stack", "offset": [0, -40], "glow": {"radius": [[30.8, 14], [34.8, 40], [36.6, 6]], "color": "amber", "alpha": 0.7}}}},
    {"id": "ink-rise", "time": [32.3, 35.6], "members": {"population": "ink"},
     "forces": {"seek": {"targets": {"point": [500, 281]}, "delayBy": "radius", "delayRange": [0, 1.2], "arrive": {"maxSpeed": 700, "slowRadius": 30, "k": 30, "damping": 6}, "consumeAt": 6},
                "noise": {"scale": 0.01, "strength": 30, "drift": 0.4}}}]}

# ---- objects on the desk (stop-motion subtree) ----
paper = {"id": "paper", "type": "group", "space": "world", "time": [3.6, 37.4], "at": [500, 280], "origin": [500, 280], "style": SHADOW,
  "tracks": {"x": [[3.6, -380], [5.2, 0, "out"], [8.14, 0], [8.9, -325, "inout"], [30.2, -325], [30.8, 0, "inout"]],
             "y": [[3.6, -320], [5.2, 0, "out"], [8.14, 0], [8.9, -150, "inout"], [30.2, -150], [30.8, 0, "inout"]],
             "scale": [[8.14, 1], [8.9, 0.55, "inout"], [30.2, 0.55], [30.8, 1.0, "inout"]], "rotation": [[3.6, -12], [5.2, 0, "out"], [8.14, 0], [8.9, -4, "inout"], [30.2, -4], [30.8, 0, "inout"]],
             "opacity": [[30.8, 1], [31.0, 0]]},
  "children": [
    {"id": "paper-sheet", "type": "svg", "space": "world", "asset": "paper-sheet", "at": [350, 180], "size": [300, 200], "time": [3.6, 37.4],
     "classStyle": {"paper": {"fill": "paper", "fillPattern": "paperTex"}, "fold": {"stroke": "#cbbfa8", "strokeWidth": 0.8}, "edge": {"stroke": "#bfb39a", "strokeWidth": 0.8}},
     "parts": {"panel-left": {"origin": [100, 100], "tracks": {"scaleX": [[3.6, 0], [6.7, 0], [7.0, 0.5, "steps(2)"], [7.3, 1, "steps(2)"]]}},
               "panel-right": {"origin": [200, 100], "tracks": {"scaleX": [[3.6, 0], [6.8, 0], [7.1, 0.5, "steps(2)"], [7.4, 1, "steps(2)"]]}}}},
    text("paper-year", "paper.year", "serif", 14, "#6b5d48", [528, 360], [4.6, 37.4], tracks_=None),
    text("paper-title", "paper.title", "serifBold", 26, "#2a2118", [500, 262], [7.3, 37.4], reveal={"mode": "words", "stagger": 0.08, "dur": 0.25, "rise": 0, "blur": 0}),
    text("paper-authors", "paper.authors", "serif", 12, "#5a4d3a", [500, 296], [7.7, 37.4], reveal={"mode": "words", "stagger": 0.08, "dur": 0.25, "rise": 0, "blur": 0}),
    {"id": "imprint", "type": "group", "space": "world", "time": [21.5, 37.4], "at": [560, 330], "origin": [560, 330], "tracks": {"rotation": [[21.5, -6]], "opacity": [[21.5, 0], [21.55, 0.92]]}, "children": [
       {"id": "imprint-frame", "type": "svg", "space": "world", "asset": "imprint", "at": [480, 302], "size": [160, 56], "time": [21.5, 37.4], "classStyle": {"frame": {"stroke": "inkRed", "strokeWidth": 2.2, "fill": "none", "opacity": 0.9}}},
       text("imprint-text", "stamp", "typeBold", 16, "inkRed", [560, 330], [21.5, 37.4], spacing=0.12)]}]}
for c in paper["children"]:
    c.pop("tracks_", None)

dictionary = {"id": "dictionary", "type": "svg", "space": "world", "asset": "dictionary", "time": [8.9, 16.0], "at": [640, 40], "size": [300, 200], "style": SHADOW,
  "classStyle": {"page": {"fill": "paper", "fillPattern": "paperTex"}, "gutter": {"stroke": "#b9ab90", "strokeWidth": 1}, "pline": {"stroke": "#a69a82", "strokeWidth": 1.2},
                 "cloth": {"fill": "dictCloth"}, "spine": {"fill": "#4d1418"}, "emboss": {"fill": "#c9a24a"}},
  "tracks": {"x": [[8.9, 420], [9.6, 0, "out"], [15.4, 0], [16.0, 500, "in"]], "rotation": [[8.9, 8], [9.6, 0, "out"]], "opacity": [[15.6, 1], [16.0, 0]]},
  "parts": {"cover": {"origin": [150, 100], "tracks": {"scaleX": [[9.8, 1], [10.1, 0, "steps(1)"], [10.4, -1.04, "steps(1)"]]}}, "left": {"tracks": {"opacity": [[10.15, 0], [10.2, 1, "hold"]]}}}}

en = row(["I", "missed", "the", "train"], 500)
de = row(["Ich", "habe", "den", "Zug", "verpasst"], 500)
en_tiles = [tile(f"en-{i}", ["en", i], (x, 300), w, [11.1, 16.0],
                 {"x": [[11.1 + i * 0.25, 790 - x], [11.6 + i * 0.25, 0, "out"], [15.4, 0], [15.9, 520, "in"]], "y": [[11.1 + i * 0.25, 140 - 300], [11.6 + i * 0.25, 0, "out"], [15.4, 0], [15.9, -60 + i * 14, "in"]],
                  "rotation": [[15.4, 0], [15.9, 30 + i * 12, "in"]], "opacity": [[11.1 + i * 0.25, 0], [11.15 + i * 0.25, 1]]}) for i, (x, w) in enumerate(en)]
de_tiles = [tile(f"de-{i}", ["de", i], (x, 360), w, [12.2, 16.0],
                 {"x": [[12.2 + i * 0.22, 790 - x], [12.7 + i * 0.22, 0, "out"], [15.4, 0], [15.9, 540, "in"]], "y": [[12.2 + i * 0.22, 140 - 360], [12.7 + i * 0.22, 0, "out"], [15.4, 0], [15.9, -40 + i * 12, "in"]],
                  "rotation": [[15.4, 0], [15.9, -25 - i * 10, "in"]], "opacity": [[12.2 + i * 0.22, 0], [12.25 + i * 0.22, 1]]}) for i, (x, w) in enumerate(de)]
pairs = [(0, 0), (1, 1), (1, 4), (2, 2), (3, 3)]
threads_tr = [{"id": f"tr-thread-{k}", "type": "path", "space": "world", "time": [13.6, 15.5], "points": [[en[a][0], 313], [T((en[a][0] + de[b][0]) / 2), 334], [de[b][0], 347]], "curve": "quadratic",
               "draw": [[13.6 + k * 0.15, 0], [14.0 + k * 0.15, 1, "out"]], "brush": {"width": 1.0, "color": "thread", "roughness": 0.2, "grain": 0}, "tracks": {"opacity": [[15.3, 1], [15.5, 0]]}} for k, (a, b) in enumerate(pairs)]
grail = {"id": "grail-glow", "type": "shape", "shape": "ellipse", "space": "world", "time": [14.3, 15.6], "center": [500, 330], "radius": [210, 70], "fill": {"radial": {"stops": [[0, "#FFD27A55"], [1, "#FFD27A00"]]}},
         "blend": "screen", "tracks": {"opacity": [[14.3, 0], [14.8, 1], [15.2, 1], [15.6, 0]]}}

weights = [0.8, 2.0, 0.5, 4.0, 1.5, 0.6, 0.5]
sent = row(["She", "took", "the", "bread", "out", "of", "the", "oven"], 500)
slot_x, slot_w = sent[-1]
sent_tiles = [tile(f"s-{i}", ["sentence", i], (x, 340), w, [16.0, 30.2],
                   {"y": [[16.0 + i * 0.18, -260], [16.3 + i * 0.18, 0, "steps(3)"]], "x": [[25.6, 0], [26.3, T(weights[i] * 1.5), "steps(3)"]],
                    "opacity": [[16.0 + i * 0.18, 0], [16.05 + i * 0.18, 1], [30.0, 1], [30.2, 0]]}) for i, (x, w) in enumerate(sent[:-1])]
slot = {"id": "slot", "type": "svg", "space": "world", "asset": "tile-blank", "time": [17.3, 30.2], "at": [T(slot_x - slot_w / 2), 327], "size": [slot_w, 26],
        "classStyle": {"blank": {"stroke": "paper", "strokeWidth": 1.4, "dash": [4, 3]}}, "tracks": {"opacity": [[17.3, 0], [17.4, 1], [30.0, 1], [30.2, 0]]}}
probs = [0.62, 0.17, 0.12, 0.09]
cand = []
for i, w in enumerate(["oven", "bag", "fridge", "box"]):
    cx = T(slot_x - 120 + i * 80); width = tw(w)
    tr = {"x": [[17.6, 0], {"loop": {"time": [17.8, 28.4], "period": 1.4, "phase": T(i * 0.23), "keys": [[0, 0], [0.5, [3, -2, 2, -3][i]], [1, 0]]}}],
          "y": [[17.6 + i * 0.12, -120], [17.9 + i * 0.12, 0, "back"]], "opacity": [[17.6 + i * 0.12, 0], [17.65 + i * 0.12, 1], [28.4, 1], [28.7, 0 if i else 1]]}
    if i == 0:
        tr["x"] = [[17.6, 0], [28.4, 0], [28.7, T(slot_x - cx), "inout"]]
        tr["y"] = [[17.6, -120], [17.9, 0, "back"], [28.4, 0], [28.7, 85, "steps(3)"]]
    cand.append(tile(f"cand-{i}", ["candidates", i], (cx, 255), width, [17.6, 30.2], tr))
    cand.append({"id": f"prob-{i}", "type": "group", "space": "world", "time": [18.0, 28.7], "children": [
        {"id": f"prob-{i}-bar", "type": "shape", "shape": "rect", "space": "world", "at": [T(cx - 30), 274], "size": [60, 5], "fill": "#e8dcc4", "time": [18.0, 28.7], "style": SHADOW},
        {"id": f"prob-{i}-fill", "type": "shape", "shape": "rect", "space": "world", "at": [T(cx - 30), 274], "size": [T(60 * probs[i]), 5], "fill": "amber", "time": [18.0, 28.7], "origin": [T(cx - 30), 276],
         "tracks": {"scaleX": [[18.0, 0], [18.6, 1, "out"]] if i else [[18.0, 0], [18.6, 1, "out"], [28.5, 1]]}},
        text(f"prob-{i}-num", ["probabilities", i], "type", 8, "#e8dcc4", [cx, 287], [18.3, 28.7])],
        "tracks": {"opacity": [[28.4, 1], [28.7, 0]]}})
tag_specs = [(0, sent[0][0], 46), (1, sent[1][0], 46), (2, T((sent[2][0] + sent[3][0]) / 2), 96)]
tabs = []
tab_colors = ["#8fb7c9", "#c9a2b7", "#b7c98f"]
for k, x, w in tag_specs:
    tabs.append({"id": f"tab-{k}", "type": "group", "space": "world", "time": [cues["L20.patterns"], 30.2], "tracks": {"y": [[cues["L20.patterns"] + k * 0.15, 30], [cues["L20.patterns"] + 0.3 + k * 0.15, 0, "steps(3)"]], "opacity": [[cues["L20.patterns"] + k * 0.15, 0], [cues["L20.patterns"] + 0.05 + k * 0.15, 1], [30.0, 1], [30.2, 0]]},
                 "style": SHADOW, "children": [{"id": f"tab-{k}-paper", "type": "svg", "space": "world", "asset": "tab", "at": [T(x - w / 2), 356], "size": [w, 18], "classStyle": {"tab": {"fill": tab_colors[k]}}},
                                               text(f"tab-{k}-word", ["tags", k], "typeBold", 7, "#2a2118", [x, 368], [cues["L20.patterns"], 30.2], spacing=0.1)]})
stamp = {"id": "stamp", "type": "svg", "space": "world", "asset": "stamp", "time": [20.9, 22.2], "at": [490, 260], "size": [140, 140], "style": {"filter": "drop-shadow(10px 14px 14px rgba(0,0,0,0.45))"},
         "classStyle": {"base": {"fill": "#7a5532"}, "handle": {"fill": "#9c7046"}, "knob": {"fill": "#b88a58"}},
         "tracks": {"scale": [[20.9, 1.6], [21.5, 1.0, "steps(3)"], [21.7, 1.0], [22.0, 1.5, "steps(2)"]], "y": [[20.9, -232], [21.5, -172, "steps(3)"], [21.7, -172], [22.0, -232, "steps(2)"]],
                    "opacity": [[20.9, 0], [21.0, 1], [21.9, 1], [22.2, 0]], "x": [[20.9, -352], [22.2, -352]]}}
attention_block = {"id": "attention-block", "type": "group", "space": "world", "time": [23.0, 30.2], "style": SHADOW,
  "tracks": {"x": [[23.0, -600], [23.5, 0, "steps(4)"]], "opacity": [[30.0, 1], [30.2, 0]]},
  "children": [{"id": "attention-paper", "type": "svg", "space": "world", "asset": "block", "at": [T(slot_x - 60), 292], "size": [120, 26], "time": [23.0, 30.2], "classStyle": {"block": {"fill": "#e8dcc4", "fillPattern": "paperTex"}, "block-edge": {"stroke": "#bfb39a", "strokeWidth": 0.8}}},
               text("attention-word", "attention", "typeBold", 10, "#2a2118", [slot_x, 305], [23.0, 30.2], spacing=0.18)]}
weights = [0.8, 2.0, 0.5, 4.0, 1.5, 0.6, 0.5]
att_threads = []
for i, (x, w) in enumerate(sent[:-1]):
    att_threads.append({"id": f"att-{i}" if i != 3 else "thread-bread", "type": "path", "space": "world", "time": [24.9, 30.2],
      "points": [[slot_x, 327], [T((slot_x + x) / 2), T(300 - abs(slot_x - x) * 0.25)], [x, 327]], "curve": "quadratic", "endsFollow": ["slot", f"s-{i}"],
      "draw": [[24.9 + i * 0.08, 0], [25.4 + i * 0.08, 1, "out"]], "brush": {"color": "thread", "roughness": 0.15, "grain": 0, "width": [[24.9, 0.6], [cues["L22.weigh"], 0.6], [cues["L22.weigh"] + 0.7, weights[i], "out"]]},
      "tracks": {"opacity": [[29.8, 1], [30.2, 0]]}})
stack = {"id": "stack", "type": "group", "space": "world", "time": [30.8, 37.4], "at": [500, 300], "origin": [500, 300], "style": SHADOW,
  "tracks": {"opacity": [[34.8, 1], [36.6, 0]], "scale": [[34.8, 1], [36.6, 0.05, "in"]]},
  "children": [{"id": f"layer-{k}", "type": "group", "space": "world", "time": [30.9 + k * 0.17, 37.4], "tracks": {"y": [[30.9 + k * 0.17, 20], [31.0 + k * 0.17, 0, "steps(1)"]], "opacity": [[30.9 + k * 0.17, 0], [30.95 + k * 0.17, 1]]},
                "children": [{"id": f"layer-{k}-slab", "type": "svg", "space": "world", "asset": "layer", "at": [390, T(330 - k * 22)], "size": [220, 70],
                              "classStyle": {"slab-top": {"fill": "paper", "fillPattern": "paperTex"}, "slab-front": {"fill": "#d9cdb5"}, "slab-side": {"fill": "#c8bba1"}}},
                             text(f"layer-{k}-label", "layer", "type", 7, "#5a4d3a", [510, T(367 - k * 22)], [30.9 + k * 0.17, 37.4])]} for k in range(6)] +
              [{"id": "stack-tab", "type": "group", "space": "world", "time": [32.0, 37.4], "tracks": {"opacity": [[32.0, 0], [32.05, 1]]}, "children": [
                 {"id": "stack-tab-paper", "type": "svg", "space": "world", "asset": "tab", "at": [560, 196], "size": [110, 24], "time": [32.0, 37.4], "classStyle": {"tab": {"fill": "amber"}}},
                 text("stack-tab-word", "transformer", "serifBold", 13, "#2a2118", [615, 211], [32.0, 37.4])]}]}

desk_objects = {"id": "desk-objects", "type": "group", "space": "world", "time": [0, 37.4], "step": STEP,
  "children": [paper, dictionary] + en_tiles + de_tiles + threads_tr + [grail] + sent_tiles + [slot] + cand + tabs + [stamp, attention_block] + att_threads + [stack]}

desk = {"id": "desk", "type": "image", "space": "world", "asset": "desk", "at": [-240, -170], "size": [1480, 902.5], "time": [0, 37.4], "fit": "cover"}
vignette = {"id": "lamp-vignette", "type": "shape", "shape": "rect", "space": "frame", "at": [0, 0], "size": [1000, 562.5], "time": [0, 37.4],
            "fill": {"radial": {"center": [330, 160], "r0": 120, "r1": 760, "stops": [[0, "#00000000"], [1, "#000000aa"]]}}}
zoom = {"id": "lift-to-library", "type": "zoomstack", "space": "frame", "time": [31.8, 37.4], "handoff": {"node": "desk-world", "cameraAt": 31.8},
        "zoom": [[31.8, 1.0], [34.8, 0.11, "inout"]], "logZoom": True, "focus": [500, 281],
        "layers": [{"ref": "desk-world", "unitsPerWorld": 1, "anchor": [500, 281], "visible": [0.05, 100],
                    "clip": {"center": [500, 281], "radius": [[31.8, 490], [32.3, 452, "inout"]], "edgeShade": {"width": 70, "alpha": 0.6, "color": "black"}}},
                   {"node": {"id": "library", "type": "image", "asset": "library", "at": [0, 0], "size": [1000, 1000], "fit": "cover"}, "unitsPerWorld": 0.112, "anchor": [500, 500], "visible": [0, 2]}],
        "fade": 0.0}
fade = {"id": "to-black", "type": "shape", "shape": "rect", "space": "frame", "at": [0, 0], "size": [1000, 562.5], "fill": "black", "time": [34.8, 37.4], "tracks": {"opacity": [[34.8, 0], [36.4, 1]]},
        "z": 50}
desk_world = {"id": "desk-world", "type": "group", "space": "world", "time": [0, 37.4], "children": [desk, desk_objects, swarm]}
# The hero stays lit while everything else dims: frame position = stack offset point through the zoomstack's end transform
# (desk (500, 298) at scale 1.2 x 0.11 about the focus (500, 281)) -> (500, 283.2). Size matches Unit 4's chalk dot at zoom 1.
spark = {"id": "hero-spark", "type": "shape", "shape": "dot", "space": "frame", "time": [35.6, 37.4], "at": [500, 283.2], "radius": 2.2, "fill": "chalk",
         "halo": {"radius": 7, "color": "amber"}, "tracks": {"opacity": [[35.6, 0], [36.6, 1]]}, "z": 60}
scenes = [{"id": "persistent", "time": [0, 37.4], "nodes": [desk_world, vignette]},
          {"id": "s-lift", "time": [31.8, 37.4], "nodes": [zoom, fade, spark]}]
unit = {"id": "u3-origin", "title": "Unit 3 · What set this in motion?", "duration": 37.4, "copy": "assets/copy.json",
  "assets": {"desk": {"src": "assets/img/desk.jpg", "kind": "image", "requestedFrom": "ChatGPT (A1)", "fallback": "assets/svg/desk-fallback.svg"},
             "paperTex": {"src": "assets/img/paper.png", "kind": "pattern", "requestedFrom": "ChatGPT (A2)", "fallback": "assets/svg/paper-texture-fallback.svg"},
             "library": {"src": "assets/img/library.jpg", "kind": "image", "requestedFrom": "ChatGPT (A3)", "fallback": "assets/svg/library-fallback.svg"},
             "paper-sheet": {"src": "assets/svg/paper-sheet.svg", "kind": "svg"}, "dictionary": {"src": "assets/svg/dictionary.svg", "kind": "svg"},
             "tile": {"src": "assets/svg/tile.svg", "kind": "svg"}, "tile-blank": {"src": "assets/svg/tile-blank.svg", "kind": "svg"}, "tab": {"src": "assets/svg/tab.svg", "kind": "svg"},
             "stamp": {"src": "assets/svg/stamp.svg", "kind": "svg"}, "imprint": {"src": "assets/svg/imprint.svg", "kind": "svg"}, "block": {"src": "assets/svg/block.svg", "kind": "svg"},
             "layer": {"src": "assets/svg/layer.svg", "kind": "svg"}, "copy": {"src": "assets/copy.json", "kind": "copy"}, "audio-spec": {"src": "assets/audio-spec.json", "kind": "audioSpec"}},
  "cues": cues, "camera": camera, "audio": audio, "duck": duck, "scenes": scenes,
  "post": {"vignette": {"amount": 0.0, "radius": 0.8}, "grain": {"amount": 0.05}}}
json.dump(unit, open('/home/claude/hadosh-production-contexts/cut/units/03-origin/unit.json', 'w'), ensure_ascii=False, indent=1)
print('ok', slot_x, slot_w)
