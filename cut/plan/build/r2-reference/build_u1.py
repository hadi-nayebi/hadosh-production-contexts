#!/usr/bin/env python3
"""Authoring aid (not part of the branch): writes Unit 1's unit.json.
The output JSON is the record of every decision; this script only saves typing for repeated layouts."""
import json, random, math

R = random.Random(1201)
T = lambda x: round(x, 3)

# ---------- narration placement (film = unit time for Unit 1) ----------
audio = [
  {"id": "A1", "asset": "../../assets/audio/agents/A1.wav", "at": 0.13, "from": 0.07, "to": 2.05, "gain_dB": 0, "fadeIn": 0.05, "fadeOut": 0.08, "bus": "agents", "filter": {"type": "bandpass", "lo": 250, "hi": 4200}},
  {"id": "A2", "asset": "../../assets/audio/agents/A2.wav", "at": 1.85, "from": 0.06, "to": 2.62, "gain_dB": 0, "fadeIn": 0.08, "fadeOut": 0.1, "bus": "agents", "filter": {"type": "bandpass", "lo": 250, "hi": 4200}},
  {"id": "A3", "asset": "../../assets/audio/agents/A3.wav", "at": 4.25, "from": 0.06, "to": 1.38, "gain_dB": 0, "fadeIn": 0.06, "fadeOut": 0.06, "bus": "agents", "filter": {"type": "bandpass", "lo": 250, "hi": 4200}},
  {"id": "A4", "asset": "../../assets/audio/agents/A4.wav", "at": 5.60, "from": 0.06, "to": 1.70, "gain_dB": 0, "fadeIn": 0.06, "fadeOut": 0.08, "bus": "agents", "filter": {"type": "bandpass", "lo": 250, "hi": 4200}},
  {"id": "L01", "asset": "../../assets/audio/narration/L01.wav", "at": 7.12, "gain_dB": 0, "bus": "voice"},
  {"id": "L02", "asset": "../../assets/audio/narration/master.wav", "at": 10.54, "from": 3.129, "to": 6.713, "gain_dB": 0, "fadeIn": 0.01, "fadeOut": 0.02, "bus": "voice"},
  {"id": "L03", "asset": "../../assets/audio/narration/master.wav", "at": 14.30, "from": 6.993, "to": 11.742, "gain_dB": 0, "fadeIn": 0.01, "fadeOut": 0.02, "bus": "voice"},
  {"id": "L04", "asset": "../../assets/audio/narration/L04.wav", "at": 18.89, "gain_dB": 0, "bus": "voice"},
  {"id": "L05", "asset": "../../assets/audio/narration/master.wav", "at": 26.29, "from": 19.795, "to": 23.003, "gain_dB": 0, "fadeIn": 0.01, "fadeOut": 0.02, "bus": "voice"},
  {"id": "L06", "asset": "../../assets/audio/narration/master.wav", "at": 29.49, "from": 23.283, "to": 25.1, "gain_dB": 0, "fadeIn": 0.01, "fadeOut": 0.02, "bus": "voice"},
  {"id": "L07", "asset": "../../assets/audio/narration/L07.wav", "at": 31.58, "gain_dB": 0, "bus": "voice"},
  {"id": "radio", "asset": "assets/audio/radio.wav", "at": 0, "gain_dB": -18, "bus": "fx"},
  {"id": "fx", "asset": "assets/audio/fx.wav", "at": 0, "gain_dB": -12, "bus": "fx"},
  {"id": "music", "asset": "assets/audio/music.wav", "at": 0, "gain_dB": -24, "fadeIn": 6.8, "fadeOut": 2.0, "bus": "music"}
]
duck = [{"bus": "music", "under": "voice", "depth_dB": -12, "attack": 0.08, "release": 0.6, "threshold_dB": -40},
        {"bus": "fx", "under": "agents", "depth_dB": -6, "attack": 0.05, "release": 0.3, "threshold_dB": -40, "_note": "static and tuning sit under each agent so the words stay intelligible"}]

# ---------- cues (from silence maps of the placed takes; word-level cues marked est.) ----------
cues = {
  "A1.on": 0.20, "A2.on": 2.05, "A3.on": 4.45, "A4.on": 5.80,
  "L01": 7.40, "L01.tokens": 9.10, "L01.end": 10.37,
  "L02": 10.67, "L02.count": 12.20, "L02.end": 14.00,
  "L03": 14.35, "L03.times": 16.60, "L03.end": 18.85,
  "L04": 19.15, "L04.pause": 22.79, "L04.trillion": 24.90, "L04.end": 26.05,
  "L05": 26.35, "L05.tenth": 27.90, "L05.end": 29.25,
  "L06": 29.59, "L06.end": 31.03,
  "L07": 31.86, "L07.google": 32.74, "L07.same": 36.40, "L07.end": 38.85,
  "exit": 38.90, "end": 41.40,
  "_note": "Word-level cues (.tokens, .count, .times, .trillion, .tenth) are estimated from pause maps; confirm by listening and adjust here only."
}

# ---------- camera (world = 1000 x 562.5) ----------
camera = {
  "ambientMute": [[29.6, 31.4]],
  "x":    [[0, 500], [4.6, 500], [7.1, 500], [14.4, 500], [15.6, 300, "inout"], [16.4, 300], [17.0, 640, "inout"], [19.0, 640], [20.4, 500, "inout"], [35.9, 500], [36.9, 500, "inout"], [38.9, 500], [41.4, 1250, "in"]],
  "y":    [[0, 281], [14.4, 281], [15.6, 300, "inout"], [16.4, 300], [17.0, 285, "inout"], [19.0, 285], [20.4, 285, "inout"], [35.9, 285], [36.9, 116, "inout"], [38.9, 116], [41.4, 281, "inout"]],
  "zoom": [[0, 2.2], [4.6, 2.2], [7.1, 1.0, "inout"], [7.4, 1.0], [10.4, 1.06, "inout"], [14.0, 1.1, "inout"], [14.6, 0.95, "inout"], [15.6, 1.25, "inout"], [16.4, 1.25], [17.0, 0.95, "inout"], [19.0, 0.95], [20.4, 0.9, "inout"], [31.6, 0.9], [32.4, 1.0, "inout"], [35.9, 1.0], [36.9, 2.0, "inout"], [38.9, 2.0], [41.4, 1.0, "inout"]],
  "rot":  [[0, 0], [32.4, 0], [35.9, 0.035, "inout"], [36.9, 0]]
}

# ---------- micro-lines layout: jittered 10 x 8 grid, center window kept clear ----------
micro = []
k = 0
for row in range(8):
    for col in range(10):
        x = 60 + col * 92 + R.uniform(-18, 18)
        y = 46 + row * 67 + R.uniform(-12, 12)
        if 300 < x < 700 and 200 < y < 360:
            continue
        if k >= 60:
            break
        micro.append({"i": k, "at": [T(x), T(y)], "t": T(R.uniform(0.9, 5.4)), "color": ["cyan", "teal", "blue", "violet"][k % 4]})
        k += 1

# ---------- text node helper ----------
def text(id, copy, font, size, color, at, time, space="world", align="center", reveal=None, opacity=None, weight=None, extra=None):
    n = {"id": id, "type": "text", "copy": copy, "font": font, "size": size, "color": color, "at": at, "align": align, "time": time, "space": space}
    if weight: n["weight"] = weight
    if reveal: n["reveal"] = reveal
    if opacity: n["tracks"] = {"opacity": opacity}
    if extra: n.update(extra)
    return n

WORDS = {"mode": "words", "stagger": 0.07, "dur": 0.6, "rise": 1.0, "blur": 0, "mask": True, "ease": "outQuint"}

agents_nodes = []
agent_spec = [("A1", "cyan", "A1.on", 1.90, [250, 168]), ("A2", "teal", "A2.on", 4.37, [740, 148]), ("A3", "blue", "A3.on", 5.75, [240, 424]), ("A4", "violet", "A4.on", 7.10, None)]
for aid, color, on, done, park in agent_spec:
    t_on = cues[on]
    tr = {"opacity": [[t_on, 1]]}
    if park:
        tr["x"] = [[done, 0], [done + 0.6, park[0] - 500, "inout"]]
        tr["y"] = [[done, 0], [done + 0.6, park[1] - 281, "inout"]]
        tr["scale"] = [[done, 1], [done + 0.6, 0.82, "inout"]]
        tr["opacity"] = [[done, 1], [done + 0.6, 0.4]]
    n = text(f"agent-{aid}", f"agent.{aid}", "mono", 15, color, [500, 281], [t_on, 9.0], reveal={"mode": "type", "cps": 18 if aid != "A2" else 19, "caret": {"blink": 0.5, "width": 0.55, "until": done}})
    n["tracks"] = tr
    n["dissolve"] = {"by": "swarm:tokens", "source": f"src-{aid}"}
    agents_nodes.append(n)

micro_nodes = {"id": "micro-lines", "type": "group", "time": [0.9, 8.0], "space": "world", "children": [
    text(f"micro-{m['i']:02d}", ["micro", m["i"]], "mono", 5.5, m["color"], m["at"], [m["t"], 8.0], align="center",
         reveal={"mode": "type", "cps": 24}, opacity=[[m["t"], 0.38], [max(m["t"], 5.8), 0.38], [max(m["t"], 5.8) + 0.6, 0.16]], extra={"dissolve": {"by": "swarm:tokens", "source": "src-micro"}})
    for m in micro]}

# ---------- swarm ----------
swarm = {
  "id": "tokens", "type": "swarm", "time": [0.0, 41.4], "space": "world", "seed": 3203, "step": 1/120,
  "populations": [
    {"id": "machine", "count": 3200, "colors": ["cyan", "teal", "blue", "violet"], "weights": [0.34, 0.22, 0.22, 0.22], "size": 1.3, "halo": {"radius": 3.0, "alpha": 0.15},
     "depthBands": [{"share": 0.2, "size": 1.5, "alpha": 0.55, "parallax": 1.25}, {"share": 0.6, "size": 1.0, "alpha": 0.9, "parallax": 1.0}, {"share": 0.2, "size": 0.6, "alpha": 0.5, "parallax": 0.8}]},
    {"id": "human", "count": 320, "colors": ["cream", "amber"], "weights": [0.6, 0.4], "size": 1.4, "halo": {"radius": 3.4, "alpha": 0.18},
     "depthBands": [{"share": 1.0, "size": 1.0, "alpha": 0.95, "parallax": 1.0}]}
  ],
  "hero": {"population": "machine", "index": 0, "size": 1.8, "coreColor": "white", "haloColor": "cyan", "haloRadius": 6, "source": {"textNode": "agent-A4", "char": "last", "at": 7.15}},
  "sources": [
    {"id": "src-A1", "population": "machine", "range": [1, 121], "kind": "textPixels", "textNode": "agent-A1", "sample": 1.4, "charDelay": "typed", "hold": 3.1, "velocity": [20, 40]},
    {"id": "src-A2", "population": "machine", "range": [121, 271], "kind": "textPixels", "textNode": "agent-A2", "sample": 1.4, "charDelay": "typed", "hold": 2.7, "velocity": [20, 40]},
    {"id": "src-A3", "population": "machine", "range": [271, 371], "kind": "textPixels", "textNode": "agent-A3", "sample": 1.4, "charDelay": "typed", "hold": 1.6, "velocity": [20, 40]},
    {"id": "src-A4", "population": "machine", "range": [371, 471], "kind": "textPixels", "textNode": "agent-A4", "sample": 1.4, "charDelay": "typed", "hold": 0.25, "velocity": [20, 40]},
    {"id": "src-micro", "population": "machine", "range": [471, 1671], "kind": "textPixels", "textGroup": "micro-lines", "sample": 1.2, "charDelay": "typed", "hold": 0.6, "velocity": [15, 30]},
    {"id": "src-ribbons", "population": "machine", "range": [1671, 3200], "kind": "edges", "birth": [5.6, 7.4], "speed": [160, 240],
     "ribbons": [{"from": [-40, 120], "dir": [1, 0.15], "width": 60}, {"from": [1040, 160], "dir": [-1, 0.1], "width": 60}, {"from": [180, -40], "dir": [0.3, 1], "width": 70},
                 {"from": [820, -40], "dir": [-0.3, 1], "width": 70}, {"from": [-40, 470], "dir": [1, -0.25], "width": 60}, {"from": [1040, 440], "dir": [-1, -0.2], "width": 60}]},
    {"id": "src-writing", "population": "human", "range": [0, 320], "kind": "textPixels", "textGroup": "writing", "sample": 1.0, "charDelay": "none", "birth": [24.9, 25.3], "velocity": [6, 14], "quota": "evenAcrossNodes"}
  ],
  "render": {"streak": 0.018, "maxStreak": 9, "blend": "lighter", "breathe": {"radius": 0.6, "period": [2, 3]},
             "pulse": [{"time": [9.4, 14.0], "axis": "x", "period": 1.6, "depth": 0.25, "members": {"population": "machine"}}],
             "streakOverride": [{"time": [32.4, 38.9], "members": {"population": "human"}, "maxStreak": 16}]},
  "phases": [
    {"id": "murmur", "time": [0.0, 7.4], "members": {"population": "machine"},
     "forces": {"flock": {"sep": [6, 1.6], "ali": [18, 1.4], "coh": [40, 1.2]}, "noise": {"scale": 0.006, "strength": 22, "drift": 0.15},
                "attract": {"lissajous": {"center": [500, 281], "amp": [190, 70], "period": 5.0, "phase": 0}, "strength": 110},
                "contain": {"rect": [20, 20, 960, 522], "strength": 60}, "maxSpeed": 210, "damping": 0.4}},
    {"id": "form-number", "time": [7.4, 14.0], "members": {"population": "machine", "range": [1, 3200]},
     "forces": {"seek": {"targets": {"text": {"copy": "title.number", "font": "display", "size": 112, "at": [500, 238], "sample": 1.25}}, "assign": "angle", "delayBy": "x", "delayRange": [0, 0.7],
                         "arrive": {"maxSpeed": 520, "slowRadius": 40, "k": 60, "damping": 9}}, "noise": {"scale": 0.02, "strength": 4, "drift": 0.3}}},
    {"id": "hero-point", "time": [7.4, 14.0], "members": {"hero": True},
     "forces": {"seek": {"targets": {"textChar": {"copy": "title.number", "font": "display", "size": 112, "at": [500, 238], "char": 1}}, "arrive": {"maxSpeed": 520, "slowRadius": 40, "k": 60, "damping": 9}}}},
    {"id": "month-ring", "time": [14.0, 15.0], "members": {"population": "machine"},
     "forces": {"orbit": {"center": [500, 290], "radius": [212, 248], "omega": 1.2, "direction": 1, "follow": {"k": 18, "damping": 6}, "enter": {"delayBy": "xReverse", "delayRange": [0, 0.5]}}, "maxSpeed": 600}},
    {"id": "ring-2024", "time": [15.0, 19.3], "members": {"population": "machine", "range": [0, 11]},
     "forces": {"orbit": {"center": [230, 300], "radius": [40, 52], "omega": 0.9, "direction": 1, "follow": {"k": 18, "damping": 6}}, "maxSpeed": 400}},
    {"id": "ring-2026", "time": [15.0, 19.3], "members": {"population": "machine", "range": [11, 3200]},
     "forces": {"orbit": {"center": [660, 290], "radius": [140, 200], "omega": 1.0, "direction": 1, "follow": {"k": 18, "damping": 6}}, "flock": {"sep": [5, 1.2]}, "maxSpeed": 600}},
    {"id": "google-sphere", "time": [19.3, 26.6], "members": {"population": "machine"},
     "forces": {"seek": {"targets": {"cluster": {"center": [300, 290], "radius": 150, "distribution": "disk", "jitter": 0.12}}, "assign": "nearest", "arrive": {"maxSpeed": 380, "slowRadius": 50, "k": 30, "damping": 8}},
                "noise": {"scale": 0.012, "strength": 22, "drift": 0.3}}},
    {"id": "human-cluster", "time": [24.9, 31.4], "members": {"population": "human"},
     "forces": {"seek": {"targets": {"cluster": {"center": [760, 290], "radius": 46, "distribution": "disk", "jitter": 0.15}}, "assign": "nearest", "arrive": {"maxSpeed": 300, "slowRadius": 40, "k": 40, "damping": 8}},
                "noise": {"scale": 0.02, "strength": 12, "drift": 0.3}}},
    {"id": "ten-clusters", "time": [26.6, 31.4], "members": {"population": "machine"},
     "forces": {"seek": {"targets": {"grid": {"groups": 10, "cols": 5, "origin": [100, 230], "spacing": [100, 120], "radius": [[28.9, 46], [29.7, 50], [30.5, 46]], "distribution": "disk", "membersBy": "index", "jitter": 0.15}},
                         "assign": "nearest", "arrive": {"maxSpeed": 420, "slowRadius": 40, "k": 40, "damping": 8}}, "noise": {"scale": 0.02, "strength": 12, "drift": 0.3}}},
    {"id": "human-breathe", "time": [28.9, 31.4], "members": {"population": "human"},
     "forces": {"seek": {"targets": {"cluster": {"center": [760, 290], "radius": [[28.9, 46], [29.7, 50], [30.5, 46]], "distribution": "disk"}}, "assign": "nearest", "arrive": {"maxSpeed": 300, "slowRadius": 40, "k": 40, "damping": 8}}}},
    {"id": "dial-outer", "time": [31.4, 38.9], "members": {"population": "machine"},
     "forces": {"orbit": {"center": [500, 290], "radius": [214, 232], "omega": 0.8, "direction": 1, "follow": {"k": 18, "damping": 6}, "enter": {"delayBy": "index", "delayRange": [0, 0.9]}}, "maxSpeed": 700}},
    {"id": "dial-inner", "time": [31.4, 38.9], "members": {"population": "human"},
     "forces": {"orbit": {"center": [500, 290], "radius": [168, 186], "laps": {"count": 10, "start": 32.74, "end": 38.74, "spread": 3.6}, "direction": 1, "follow": {"k": 90, "damping": 16}}}},
    {"id": "exit-beam", "time": [38.9, 41.4], "members": {"population": "all"},
     "forces": {"seek": {"targets": {"line": {"from": [1100, 281], "to": [1500, 281], "spread": 3}}, "assign": "orderX", "delayBy": "distance", "delayRange": [0, 0.8], "arrive": {"maxSpeed": 1100, "slowRadius": 60, "k": 50, "damping": 7}}}},
    {"id": "hero-exit", "time": [38.9, 41.4], "members": {"hero": True},
     "forces": {"seek": {"targets": {"point": [1520, 281]}, "arrive": {"maxSpeed": 1200, "slowRadius": 40, "k": 50, "damping": 7}}}}
  ],
  "gates": [{"id": "processing-gate", "time": [32.4, 38.9], "at": [500, 113], "radius": 14, "members": {"population": "human"},
             "onPass": {"rim": {"color": "cyan", "width": 0.6}, "flash": {"gain": 1.8, "life": 0.18},
                        "label": {"time": [36.4, 38.9], "copyList": "gate.words", "font": "body", "size": 12, "color": "cream", "offset": [0, -10], "life": 0.5, "every": 0.24}}}]
}

# ---------- scenes ----------
scenes = []
scenes.append({"id": "persistent", "time": [0, 41.4], "nodes": [
  {"id": "space", "type": "shape", "space": "frame", "time": [0, 41.4], "shape": "rect", "at": [0, 0], "size": [1000, 562.5],
   "fill": {"radial": {"center": [500, 300], "r0": 20, "r1": 640, "stops": [[0, "dark1"], [1, "dark0"]]}}, "tracks": {"opacity": [[0, 0], [0.4, 0.35], [7.4, 1.0], [41.4, 1.0]]}},
  {"id": "haze", "type": "swarmDensity", "of": "tokens", "space": "world", "time": [5.0, 41.4], "radius": 60, "color": "cyan", "alpha": 0.03},
  swarm
]})

scenes.append({"id": "s1-radio", "time": [0, 9.0], "nodes": agents_nodes + [micro_nodes]})

scenes.append({"id": "s2-number", "time": [7.4, 15.0], "nodes": [
  text("tokens-word", "title.tokens", "display", 40, "ink", [500, 330], [cues["L01.tokens"], 14.6], reveal=WORDS, opacity=[[13.8, 1], [14.3, 0]]),
  text("month-line", "title.month", "body", 23, "ink", [500, 369], [cues["L01.tokens"] + 0.45, 14.6], reveal=WORDS, opacity=[[13.8, 1], [14.3, 0]]),
  text("google-line", "title.google", "body", 17, "amber", [500, 404], [cues["L02"], 14.6], reveal=WORDS, opacity=[[13.8, 1], [14.3, 0]]),
  {"id": "month-dial", "type": "shape", "shape": "ringTicks", "space": "world", "time": [cues["L02"], 15.0], "center": [500, 290], "radius": 230, "ticks": 30, "tickLength": 6,
   "stroke": "white", "strokeWidth": 1, "draw": [[cues["L02"] + 0.1, 0], [cues["L02.end"] - 0.2, 1, "linear"]], "head": {"radius": 3, "color": "white", "glow": 10},
   "tracks": {"opacity": [[cues["L02"], 0.3], [14.4, 0.3], [15.0, 0]]}, "affects": {"swarm": "tokens", "flare": {"radius": 30, "gain": 1.6}}}
]})

scenes.append({"id": "s3-growth", "time": [14.6, 19.6], "nodes": [
  text("label-2024", "rings.2024", "display", 18, "dim", [230, 372], [15.2, 19.6], reveal=WORDS, opacity=[[18.9, 1], [19.4, 0]]),
  text("label-2026", "rings.2026", "display", 18, "dim", [660, 512], [16.6, 19.6], reveal=WORDS, opacity=[[18.9, 1], [19.4, 0]]),
  {"id": "arc-two-years", "type": "path", "space": "world", "time": [16.0, 19.6], "source": {"asset": "arc", "element": "arc"},
   "draw": [[16.0, 0], [16.8, 1, "out"]], "brush": {"width": 1.2, "color": "dim", "roughness": 0, "grain": 0}, "tracks": {"opacity": [[18.9, 1], [19.4, 0]]}},
  {"id": "arc-head", "type": "path", "space": "world", "time": [16.7, 19.6], "source": {"asset": "arc", "element": "head"},
   "draw": [[16.7, 0], [16.9, 1]], "brush": {"width": 1.2, "color": "dim", "roughness": 0, "grain": 0}, "tracks": {"opacity": [[18.9, 1], [19.4, 0]]}},
  text("label-years", "rings.years", "body", 15, "dim", [405, 118], [16.5, 19.6], reveal=WORDS, opacity=[[18.9, 1], [19.4, 0]]),
  text("counter-300", "rings.counter", "display", 54, "amber", [890, 168], [cues["L03.times"], 19.6], reveal={"mode": "counter", "from": 1, "to": 300, "dur": 1.2, "ease": "out", "format": "rings.counter"},
       opacity=[[cues["L03.times"], 0], [cues["L03.times"] + 0.2, 1], [18.9, 1], [19.4, 0]])
]})

writing = {"id": "writing", "type": "group", "space": "world", "time": [20.0, 25.4], "children": [
  text("w-F1", "writing.F1", "serifItalic", 18, "cream", [560, 120], [20.0, 25.4], align="left", reveal={"mode": "type", "cps": 40}),
  {"id": "w-F2", "type": "group", "time": [20.6, 25.4], "space": "world", "children": [
     text("w-F2-head", "writing.F2.head", "serifBold", 14, "cream", [560, 165], [20.6, 25.4], align="left", reveal={"mode": "type", "cps": 45}),
     text("w-F2-body", "writing.F2.body", "body", 9.5, "cream", [560, 202], [20.9, 25.4], align="left", reveal={"mode": "type", "cps": 70}, extra={"lineHeight": 1.3})]},
  text("w-F3", "writing.F3", "serif", 10, "cream", [775, 180], [21.2, 25.4], align="left", reveal={"mode": "type", "cps": 70}, extra={"lineHeight": 1.3}),
  text("w-F4", "writing.F4", "body", 11, "cream", [560, 262], [21.8, 25.4], align="left", reveal={"mode": "type", "cps": 60}, extra={"lineHeight": 1.3, "style": {"textDecoration": "underline", "textDecorationColor": "amber", "textUnderlineOffset": "2px"}}),
  text("w-F5", "writing.F5", "type", 8.5, "cream", [735, 262], [22.4, 25.4], align="left", reveal={"mode": "type", "cps": 60}, extra={"lineHeight": 1.3}),
  text("w-F6", "writing.F6", "serifItalic", 16, "cream", [620, 326], [23.0, 25.4], align="left", reveal={"mode": "type", "cps": 30}, extra={"lineHeight": 1.3})
], "dissolve": {"by": "swarm:tokens", "source": "src-writing"}}

scenes.append({"id": "s4-human", "time": [19.3, 31.6], "nodes": [
  text("google-label", "google.label", "display", 20, "cyan", [300, 470], [20.6, 31.6], reveal=WORDS, opacity=[[31.0, 1], [31.5, 0]]),
  text("google-sub", "google.sub", "body", 12, "dim", [300, 494], [20.9, 31.6], reveal=WORDS, opacity=[[31.0, 1], [31.5, 0]]),
  writing,
  text("human-label", "human.label", "display", 22, "cream", [760, 405], [cues["L04.trillion"], 31.6], reveal=WORDS, opacity=[[31.0, 1], [31.5, 0]]),
  text("human-sub", "human.sub", "body", 12, "dim", [760, 430], [cues["L04.trillion"] + 0.3, 31.6], reveal=WORDS, opacity=[[31.0, 1], [31.5, 0]])
]})

counts = {"id": "cluster-counts", "type": "group", "space": "world", "time": [27.0, 31.6], "children": [
  text(f"count-{i+1}", ["tenth.counts", i], "body", 10, "dim", [100 + (i % 5) * 100, 230 + (i // 5) * 120 + 62], [27.0 + i * 0.2, 31.6], reveal=WORDS, opacity=[[31.0, 1], [31.5, 0]]) for i in range(10)]}
scenes.append({"id": "s5-tenth", "time": [26.6, 32.4], "nodes": [
  counts,
  text("ratio-tenth", "tenth.ratio", "display", 56, "cream", [500, 100], [cues["L05.tenth"], 32.4], reveal=WORDS, opacity=[[31.6, 1], [32.1, 0]])
]})

scenes.append({"id": "s6-dial", "time": [31.4, 39.4], "nodes": [
  {"id": "dial", "type": "shape", "shape": "ringTicks", "space": "world", "time": [31.4, 39.4], "center": [500, 290], "radius": 200, "ticks": 30, "tickLength": 6,
   "stroke": "white", "strokeWidth": 1, "draw": [[31.4, 0], [32.4, 1, "inout"]], "tracks": {"opacity": [[31.4, 0.28], [38.9, 0.28], [39.4, 0]]}},
  {"id": "gate-arc", "type": "shape", "shape": "arc", "space": "world", "time": [32.0, 39.4], "center": [500, 290], "radius": 177, "from": -1.7, "to": -1.44,
   "stroke": "gate", "strokeWidth": 2.4, "glow": 8, "tracks": {"opacity": [[32.0, 0], [32.4, 1], [38.9, 1], [39.4, 0]]}},
  text("lap-counter", "dial.counter", "display", 64, "amber", [500, 296], [32.74, 39.4],
       reveal={"mode": "counter", "steps": [[33.34, 1], [33.94, 2], [34.54, 3], [35.14, 4], [35.74, 5], [36.34, 6], [36.94, 7], [37.54, 8], [38.14, 9], [38.74, 10]], "format": "dial.counter", "pop": 0.12},
       opacity=[[32.74, 0], [33.2, 1], [38.74, 1], [38.9, 0]]),
  text("lap-final", "dial.final", "display", 40, "amber", [500, 296], [38.74, 39.4], reveal=WORDS, opacity=[[38.74, 1], [39.3, 0]])
]})

unit = {
  "id": "u1-scale", "title": "Unit 1 · The scale", "duration": 41.4,
  "copy": "assets/copy.json",
  "assets": {
    "arc": {"src": "assets/svg/arc-two-years.svg", "kind": "svg"},
    "copy": {"src": "assets/copy.json", "kind": "copy"},
    "audio-spec": {"src": "assets/audio-spec.json", "kind": "audioSpec"}
  },
  "cues": cues, "camera": camera, "audio": audio, "duck": duck, "scenes": scenes,
  "post": {"vignette": {"amount": 0.38, "radius": 0.78}, "grain": {"amount": 0.04}}
}
json.dump(unit, open('/home/claude/hadosh-production-contexts/cut/units/01-scale/unit.json', 'w'), ensure_ascii=False, indent=1)
print('scenes', len(scenes), 'micro', len(micro))
