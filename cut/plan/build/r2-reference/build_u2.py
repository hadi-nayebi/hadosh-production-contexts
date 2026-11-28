#!/usr/bin/env python3
"""Authoring aid (not in the branch): writes Unit 2 unit.json. The JSON is the record."""
import json, random
R = random.Random(2203)
T = lambda x: round(x, 3)
M = "../../assets/audio/narration/master.wav"

def clip(id, at, a, b):
    return {"id": id, "asset": M, "at": at, "from": a, "to": b, "gain_dB": 0, "fadeIn": 0.01, "fadeOut": 0.02, "bus": "voice"}
audio = [clip("L08", 1.0, 35.457, 40.578), clip("L09", 6.578, 40.858, 44.067), clip("L10", 9.907, 44.347, 47.943), clip("L11", 13.683, 48.223, 51.048),
         clip("L12", 16.188, 51.328, 54.54), clip("L13", 19.64, 54.82, 58.322), clip("L14", 23.722, 58.602, 66.062), clip("L15", 31.561, 66.341, 71.097),
         clip("L16", 36.918, 71.378, 72.649), clip("L17", 39.389, 72.929, 80.42),
         {"id": "fx", "asset": "assets/audio/fx.wav", "at": 0, "gain_dB": -12, "bus": "fx"},
         {"id": "music", "asset": "assets/audio/music.wav", "at": 0, "gain_dB": -24, "bus": "music"}]
duck = [{"bus": "music", "under": "voice", "depth_dB": -12, "attack": 0.08, "release": 0.6, "threshold_dB": -40}]
cues = {"L08": 1.023, "L08.work": 3.363, "L08.end": 5.543, "L09": 6.6, "L09.answer": 7.9, "L09.end": 9.6, "L10": 10.1, "L10.doc": 11.58, "L10.end": 13.28,
        "L11": 13.9, "L11.end": 16.0, "L12": 16.5, "L12.end": 19.2, "L13": 19.7, "L13.end": 22.98, "crane": 23.0,
        "L14": 23.8, "L14.tokens": 27.48, "L14.end": 31.08, "L15": 31.8, "L15.end": 36.04, "L16": 37.0, "L16.end": 37.94,
        "L17": 39.4, "L17.era": 43.6, "L17.end": 46.66, "dive": 46.7, "end": 49.4,
        "_note": "Word-level cues (.answer, .doc, .tokens, .era) estimated from the master pause map; confirm by listening."}

camera = {
  "ambientMute": [[36.9, 39.4]],
  "x":    [[0, 60], [1.0, 60], [2.6, 480, "inout"], [3.4, 480], [5.2, 1600, "inout"], [5.6, 1600], [6.5, 900, "inout"], [9.4, 900], [10.3, 1350, "inout"], [13.3, 1350], [14.2, 1800, "inout"],
           [15.9, 1800], [16.8, 2250, "inout"], [19.1, 2250], [20.0, 2700, "inout"], [23.0, 2700], [24.4, 1600, "inout"], [31.8, 1680, "linear"]],
  "y":    [[0, 281], [2.6, 281], [3.4, 281], [5.2, 200, "inout"], [5.6, 200], [6.5, 160, "inout"], [13.3, 160], [14.2, 165, "inout"], [19.1, 165], [20.0, 175, "inout"], [23.0, 175], [24.4, -40, "inout"], [31.8, -20, "linear"]],
  "zoom": [[0, 1.6], [1.0, 1.6], [2.6, 1.0, "inout"], [3.4, 1.0], [5.2, 0.32, "inout"], [5.6, 0.32], [6.5, 2.0, "inout"], [9.4, 2.0], [10.3, 2.0, "inout"], [13.3, 2.0], [14.2, 1.6, "inout"],
           [15.2, 1.3, "inout"], [15.9, 1.3], [16.8, 1.5, "inout"], [19.1, 1.5], [20.0, 1.8, "inout"], [23.0, 1.8], [24.4, 0.36, "inout"], [31.8, 0.43, "linear"]]
}

DEV_STYLE = {"ln": {"stroke": "cyan", "strokeWidth": 1.2, "fill": "none"}, "acc": {"stroke": "amber", "strokeWidth": 1.4, "fill": "none"}, "panel": {"fill": "#071a28"},
             "dot": {"fill": "teal"}, "pin": {"fill": "cyan"}, "dim": {"stroke": "dim", "strokeWidth": 1}}
WORDS = {"mode": "words", "stagger": 0.07, "dur": 0.6, "rise": 1.0, "blur": 0, "mask": True, "ease": "outQuint"}
def text(id, copy, font, size, color, at, time, align="center", reveal=None, opacity=None, **kw):
    n = {"id": id, "type": "text", "space": "world", "copy": copy, "font": font, "size": size, "color": color, "at": at, "align": align, "time": time}
    if reveal: n["reveal"] = reveal
    if opacity: n["tracks"] = {"opacity": opacity}
    n.update(kw); return n
def svgnode(id, asset, at, size, time, parts=None, opacity=None, style=DEV_STYLE):
    n = {"id": id, "type": "svg", "space": "world", "asset": asset, "at": at, "size": size, "time": time, "classStyle": style}
    if parts: n["parts"] = parts
    if opacity: n["tracks"] = {"opacity": opacity}
    return n
def proc_parts(ids, t0, t1, period=0.42):
    # processing dots flicker while busy (loop), staggered phases
    return {f"p{i}": {"tracks": {"opacity": {"loop": {"time": [t0, t1], "period": period, "phase": T((i * 0.137) % 1), "keys": [[0, 0.25], [0.5, 1.0], [1.0, 0.25]]}}}} for i in ids}

flow_tokens = {"id": "token-current", "type": "flow", "space": "world", "time": [0, 46.7], "paths": {"asset": "circuit", "elements": ["bus", "b1", "b2", "b3", "b4", "b5"]},
  "routes": [{"path": "bus", "from": 0, "emit": [[0.0, 0], [0.3, 14], [3.0, 30], [46.7, 30]], "branches": [
      {"at": 0.281, "path": "b1", "share": 0.2, "open": 3.95}, {"at": 0.422, "path": "b2", "share": 0.2, "open": 4.45}, {"at": 0.5625, "path": "b3", "share": 0.2, "open": 4.95},
      {"at": 0.703, "path": "b4", "share": 0.2, "open": 5.45}, {"at": 0.844, "path": "b5", "share": 0.2, "open": 5.95}]}],
  "speed": [[0, 260], [36.9, 260], [37.3, 0, "out"], [39.4, 0], [40.0, 260, "inout"]], "spacing": 6,
  "pulse": {"size": 1.3, "halo": 3.5, "tail": 0.035, "colors": ["cyan", "teal", "blue", "violet"], "blend": "lighter"},
  "wireDraw": [{"path": "bus", "draw": [[0, 0.02], [2.6, 0.2, "out"], [5.2, 1, "inout"]]}, {"path": "b1", "draw": [[3.95, 0], [4.15, 1]]}, {"path": "b2", "draw": [[4.45, 0], [4.65, 1]]},
               {"path": "b3", "draw": [[4.95, 0], [5.15, 1]]}, {"path": "b4", "draw": [[5.45, 0], [5.65, 1]]}, {"path": "b5", "draw": [[5.95, 0], [6.15, 1]]}],
  "wire": {"color": "wire", "litColor": "wireLit", "width": 1.4, "glow": 6}}

flow_electric = {"id": "electron-current", "type": "flow", "space": "world", "time": [24.2, 46.7], "paths": {"asset": "circuit-e", "elements": ["bus", "e1", "e2", "e3", "e4", "e5"]},
  "routes": [{"path": "bus", "from": 0, "emit": [[24.2, 0], [24.8, 30], [46.7, 30]], "branches": [{"at": 0.281, "path": "e1", "share": 0.2, "open": 24.9}, {"at": 0.422, "path": "e2", "share": 0.2, "open": 25.0},
      {"at": 0.5625, "path": "e3", "share": 0.2, "open": 25.1}, {"at": 0.703, "path": "e4", "share": 0.2, "open": 25.2}, {"at": 0.844, "path": "e5", "share": 0.2, "open": 25.3}]}],
  "speed": [[24.2, 260], [36.9, 260], [37.3, 0, "out"], [39.4, 0], [40.0, 260, "inout"]], "spacing": 6,
  "pulse": {"size": 1.1, "halo": 3.0, "tail": 0.03, "colors": ["electron"], "blend": "lighter"},
  "wireDraw": [{"path": "bus", "draw": [[24.2, 0], [25.4, 1, "inout"]]}] + [{"path": f"e{i}", "draw": [[24.9 + 0.1 * (i - 1), 0], [25.1 + 0.1 * (i - 1), 1]]} for i in range(1, 6)],
  "wire": {"color": "wire", "litColor": "electron", "width": 1.4, "glow": 6}}

hero = {"id": "hero", "type": "follow", "space": "world", "time": [0, 3.0], "path": {"asset": "circuit", "element": "bus"}, "progress": [[0, 0.0], [2.8, 0.17, "out"]], "orient": False,
        "child": {"id": "hero-dot", "type": "shape", "shape": "dot", "radius": 1.8, "fill": "white", "halo": {"radius": 6, "color": "cyan"}, "streak": {"factor": 0.018, "max": 9}}}

# ----- devices -----
devices = [
  svgnode("dev-search", "device-search", [780, 75], [240, 170], [3.9, 46.7], parts=proc_parts(range(24), 7.0, 8.6)),
  svgnode("dev-voice", "device-voice", [1220, 75], [260, 170], [4.4, 46.7],
          parts={**{f"w{i}": {"tracks": {"scaleY": {"loop": {"time": [10.1, 11.4], "period": 0.32, "phase": T((i * 0.173) % 1), "keys": [[0, 0.25], [0.5, 1.0], [1.0, 0.25]]}}}, "origin": "center"} for i in range(20)},
                 **proc_parts(range(15), 10.3, 13.0)}),
  svgnode("dev-speechbank", "device-speechbank", [1640, 85], [320, 160], [4.9, 46.7], parts=proc_parts(range(24), 14.0, 16.2, 0.3)),
  svgnode("dev-searchbank", "device-searchbank", [2090, 85], [320, 160], [5.4, 46.7],
          parts={f"c{i}": {"tracks": {"fill": [[16.9 + i * 0.045, "none"], [16.95 + i * 0.045, "teal", "hold"]], "fillOpacity": [[16.9 + i * 0.045, 0], [17.1 + i * 0.045, 0.35]]}} for i in range(48)}),
  svgnode("dev-translate", "device-translate", [2550, 105], [300, 140], [5.9, 46.7])
]
labels = [text(f"label-{k}", f"dev.{k}", "mono", 9, "dim", [x, 62], [t, 46.7], reveal=WORDS, spacing=0.12, out=[11.3, 11.58] if k == "voice" else [27.3, 27.6]) for k, x, t in
          [("search", 900, 4.0), ("voice", 1350, 4.5), ("speechbank", 1800, 5.0), ("searchbank", 2250, 5.5), ("translate", 2700, 6.0)]]
doc_label = text("label-doc", "dev.doc", "mono", 9, "dim", [1350, 62], [11.58, 46.7], reveal=WORDS, spacing=0.12, out=[27.3, 27.6])
relabels = [text(f"relabel-{k}", f"relabel.{k}", "mono", 9, "teal", [x, 62], [27.48, 46.7], reveal=WORDS, spacing=0.12) for k, x in
            [("search", 900), ("voice", 1350), ("speechbank", 1800), ("searchbank", 2250), ("translate", 2700)]]

search_io = [
  text("search-query", "search.query", "mono", 7.5, "ink", [798, 113], [6.6, 46.7], align="left", reveal={"mode": "type", "cps": 32}),
  text("search-answer", "search.answer", "body", 8.5, "ink", [798, 168], [7.9, 46.7], align="left", valign="top", maxWidth=204, lineHeight=1.35, reveal={"mode": "words", "stagger": 0.07, "dur": 0.3, "rise": 0.2, "blur": 2})
]
voice_io = [
  text("voice-transcript", "voice.transcript", "body", 7, "ink", [1392, 112], [10.6, 46.7], align="left", valign="top", maxWidth=72, lineHeight=1.35,
       reveal={"mode": "words", "stagger": 0.08, "dur": 0.3, "rise": 0.2, "blur": 2}, opacity=[[11.58, 1], [11.9, 0]]),
  {"id": "doc-long", "type": "group", "space": "world", "time": [11.4, 13.2], "at": [1060, 100], "origin": [1060, 160],
   "tracks": {"x": [[11.4, -40], [11.9, 0, "out"], [12.2, 0], [12.8, 300, "in"]], "scaleY": [[12.2, 1], [12.8, 0.12, "inout"]], "scaleX": [[12.2, 1], [12.8, 0.6, "inout"]], "opacity": [[11.4, 0], [11.7, 1], [12.6, 1], [12.8, 0]]},
   "children": [text("doc-lines", "doc.long", "body", 4.6, "dim", [1060, 100], [11.4, 13.2], align="left", valign="top", lineHeight=1.4)]},
  text("doc-summary", "doc.summary", "body", 7.5, "amber", [1392, 112], [12.6, 46.7], align="left", valign="top", maxWidth=72, lineHeight=1.35, reveal=WORDS)
]
waves = {"id": "speech-waves", "type": "instance", "space": "world", "time": [13.9, 16.4], "asset": "mini-wave", "count": 120, "size": [24, 10], "classStyle": {"acc": {"stroke": "amber", "strokeWidth": 1, "fill": "none"}},
         "layout": {"random": {"rect": [1650, -40, 300, 90], "seed": 2204}},
         "stagger": {"birth": {"from": 13.9, "spread": 1.8}, "tracks": {"y": [[0, 0], [0.9, 150, "in"]], "x": [[0, 0], [0.9, "toward:1730", "in"]], "opacity": [[0, 0], [0.1, 0.9], [0.8, 0.9], [0.9, 0]], "scale": [[0.6, 1], [0.9, 0.4]]}}}
wall = {"id": "transcript-wall", "type": "instance", "space": "world", "time": [14.3, 46.7], "asset": "text-line", "count": 30, "size": [90, 2.4], "classStyle": {"line": {"fill": "ink", "opacity": 0.75}},
        "layout": {"grid": {"origin": [1854, 205], "cols": 1, "rows": 30, "step": [0, -3.0]}},
        "stagger": {"birth": {"from": 14.3, "every": 0.055}, "tracks": {"scaleX": [[0, 0], [0.2, 1, "out"]], "opacity": [[0, 0], [0.1, 1]]}, "originX": "left"}}
speech_label = text("speech-label", "speechbank.label", "mono", 10, "amber", [1800, 46], [14.4, 46.7], reveal=WORDS, spacing=0.06, out=[27.3, 27.6])
searches = {"id": "mini-searches", "type": "instance", "space": "world", "time": [16.5, 19.2], "asset": "mini-search", "count": 140, "size": [30, 8],
            "classStyle": {"ln": {"stroke": "cyan", "strokeWidth": 0.8, "fill": "none"}, "dim": {"stroke": "dim", "strokeWidth": 0.8}},
            "layout": {"random": {"rect": [2100, -40, 280, 90], "seed": 2205}},
            "stagger": {"birth": {"from": 16.5, "spread": 2.2}, "tracks": {"y": [[0, 0], [0.8, 150, "in"]], "x": [[0, 0], [0.8, "toward:2170", "in"]], "opacity": [[0, 0], [0.1, 0.9], [0.7, 0.9], [0.8, 0]], "scale": [[0.5, 1], [0.8, 0.4]]}}}
cards = []
for i, x in enumerate([2010, 2250, 2490]):
    t0 = 17.2 + i * 0.55
    cards.append({"id": f"card-{i+1}", "type": "group", "space": "world", "time": [t0, 23.4], "children": [
        {"id": f"card-{i+1}-bg", "type": "shape", "shape": "rect", "space": "world", "at": [x - 100, 300], "size": [200, 46], "radius": 4, "fill": "#071a28", "stroke": "cyan", "strokeWidth": 0.8, "time": [t0, 23.4],
         "tracks": {"opacity": [[t0, 0], [t0 + 0.25, 1]], "scaleY": [[t0, 0.2], [t0 + 0.3, 1, "back"]]}, "origin": [x, 323]},
        text(f"card-{i+1}-q", f"searchbank.q{i+1}", "mono", 7, "dim", [x - 92, 311], [t0 + 0.1, 23.4], align="left", reveal={"mode": "type", "cps": 40}),
        text(f"card-{i+1}-a", f"searchbank.a{i+1}", "body", 8, "ink", [x - 92, 330], [t0 + 0.5, 23.4], align="left", reveal={"mode": "words", "stagger": 0.06, "dur": 0.3, "rise": 0.2, "blur": 2})]})
search_label = text("search-label", "searchbank.label", "mono", 10, "amber", [2250, 46], [17.0, 46.7], reveal=WORDS, spacing=0.06, out=[27.3, 27.6])
translate = [
  text("tr-en", "translate.en", "mono", 10, "ink", [2700, 149], [19.8, 46.7], reveal={"mode": "type", "cps": 30}),
  text("tr-es", "translate.es", "mono", 10, "amber", [2700, 199], [20.9, 46.7], reveal={"mode": "scramble", "fromCopy": "translate.en", "stagger": 0.03, "dur": 0.3, "glyphs": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz", "seed": 7})
]

# ----- L14 electric circuit -----
LOAD_STYLE = {"ln": {"stroke": "electron", "strokeWidth": 1.2, "fill": "none"}, "acc": {"stroke": "electron", "strokeWidth": 1.6, "fill": "none"}, "glow": {"fill": "electron", "opacity": 0}}
loads = [
  svgnode("load-bulb-1", "load-bulb", [852, -366], [96, 128], [24.9, 46.7], style=LOAD_STYLE, parts={"glow": {"tracks": {"opacity": [[25.3, 0], [25.7, 0.35], [36.9, 0.35], [37.3, 0.1], [39.4, 0.1], [40.0, 0.35]]}}}),
  svgnode("load-motor", "load-motor", [1294, -366], [112, 128], [25.0, 46.7], style=LOAD_STYLE, parts={"rotor": {"tracks": {"rotation": {"loop": {"time": [25.4, 46.7], "period": 0.9, "keys": [[0, 0], [1, 360, "linear"]], "pauseWhen": [36.9, 39.4]}}}, "origin": [35, 32]}}),
  svgnode("load-heater", "load-heater", [1736, -366], [128, 128], [25.1, 46.7], style=LOAD_STYLE, parts={"coil": {"tracks": {"glow": [[25.5, 0], [26.2, 8]]}}}),
  svgnode("load-radio", "load-radio", [2186, -366], [128, 128], [25.2, 46.7], style=LOAD_STYLE,
          parts={"wave1": {"tracks": {"opacity": {"loop": {"time": [25.6, 46.7], "period": 1.0, "keys": [[0, 0.2], [0.5, 1], [1, 0.2]]}}}}, "wave2": {"tracks": {"opacity": {"loop": {"time": [25.6, 46.7], "period": 1.0, "phase": 0.5, "keys": [[0, 0.2], [0.5, 1], [1, 0.2]]}}}}}),
  svgnode("load-bulb-2", "load-bulb", [2652, -366], [96, 128], [25.3, 46.7], style=LOAD_STYLE, parts={"glow": {"tracks": {"opacity": [[25.7, 0], [26.1, 0.35]]}}})
]
analogy = [text("analogy-electric", "analogy.electric", "mono", 60, "electron", [300, -470], [24.6, 46.7], align="left", reveal=WORDS, spacing=0.08),
           text("analogy-tokens", "analogy.tokens", "mono", 60, "cyan", [300, 380], [27.48, 46.7], align="left", reveal=WORDS, spacing=0.08)]
building = svgnode("building", "building", [-200, -520], [3600, 960], [30.6, 46.7], style={"wall": {"stroke": "cyan", "strokeWidth": 10, "fill": "none", "opacity": 0.6}, "wall2": {"stroke": "cyan", "strokeWidth": 4, "fill": "none", "opacity": 0.35}},
                   opacity=[[30.6, 0], [31.6, 1]])

world_group = {"id": "world-circuits", "type": "group", "space": "world", "time": [0, 46.7], "children":
  [flow_tokens, flow_electric, {"id": "electric-circuit", "type": "svg", "space": "world", "asset": "circuit-e", "at": [0, -562.5], "size": [3200, 562.5], "time": [24.2, 46.7], "classStyle": {"wire": {"stroke": "none"}, "pin": {"fill": "electron"}}},
   {"id": "token-circuit", "type": "svg", "space": "world", "asset": "circuit", "at": [0, 0], "size": [3200, 562.5], "time": [0, 46.7], "classStyle": {"wire": {"stroke": "none"}, "pin": {"fill": "cyan"}}},
   text("terminal-label", "terminal", "mono", 8, "cyan", [120, 262], [0.6, 46.7], reveal=WORDS, spacing=0.12),
   hero] + devices + labels + [doc_label] + relabels + search_io + voice_io + [waves, wall, speech_label, searches, search_label] + cards + translate + loads + analogy + [building]}

# ----- infinity zoom (L15) and globe -----
cities = [[40.7, -74.0], [51.5, -0.1], [35.7, 139.7], [19.4, -99.1], [-23.5, -46.6], [28.6, 77.2], [31.2, 121.5], [30.0, 31.2], [-33.9, 151.2], [6.5, 3.4], [55.8, 37.6], [1.35, 103.8],
          [34.1, -118.2], [41.9, -87.6], [-34.6, -58.4], [-1.3, 36.8], [25.2, 55.3], [37.6, 127.0], [48.9, 2.35], [43.7, -79.4], [4.7, -74.1], [-6.2, 106.8], [14.6, 121.0], [39.9, 116.4]]
arcs = []
for i in range(60):
    a, b = R.sample(range(len(cities)), 2)
    arcs.append({"from": cities[a], "to": cities[b], "lift": T(R.uniform(0.08, 0.22)), "flow": {"pulses": 3, "speed": T(R.uniform(0.25, 0.45))}})
sphere = {"id": "earth", "type": "sphere", "space": "frame", "time": [31.8, 49.4], "mask": "landmask", "samples": 6000, "seed": 2206,
          "center": [[0, [500, 290]], [39.4, [500, 290]], [40.6, [500, 610], "inout"], [46.7, [500, 610]], [49.4, [500, 290], "in"]],
          "radius": [[0, 200], [39.4, 200], [40.6, 260, "inout"], [46.7, 260], [49.4, 9000, "in"]],
          "lon": [[0, -74.0], [36.4, -74.0], [36.9, -70.0, "out"], [37.3, -69.6, "out"], [39.4, -69.6], [46.7, -40.0, "linear"], [47.4, -74.0, "inout"]],
          "lat": [[0, 40.7], [39.4, 40.7], [40.6, 22.0, "inout"], [46.7, 22.0], [47.4, 40.7, "inout"]],
          "point": {"size": 1.4, "color": "cyan", "alpha": 0.95, "backfaceAlpha": 0.0}, "lights": {"cities": cities, "size": 2.2, "color": "amber", "glow": 6},
          "arcs": arcs, "arcStyle": {"color": "teal", "width": 0.6, "alpha": 0.45}, "arcPulse": {"size": 1.4, "colors": ["cyan", "teal", "violet"]},
          "arcSpeed": [[31.8, 1], [36.9, 1], [37.3, 0, "out"], [39.4, 0], [40.0, 1]],
          "limbGlow": {"color": "amber", "width": [[0, 0], [43.6, 0], [45.0, 14, "out"], [49.4, 14]], "arc": [-120, 120]},
          "atmosphere": {"color": "blue", "width": 10, "alpha": 0.25}}
zoomstack = {"id": "infinity-zoom", "type": "zoomstack", "space": "frame", "time": [31.8, 49.4],
  "handoff": {"node": "world-circuits", "cameraAt": 31.8},
  "zoom": [[31.8, 1.0], [32.4, 0.6, "in"], [35.6, 6e-5, "linear"], [36.4, 3.6e-5, "out"]], "logZoom": True, "focus": [500, 290],
  "layers": [
    {"ref": "world-circuits", "unitsPerWorld": 1, "anchor": [1600, -30], "visible": [1e-2, 1e9]},
    {"node": {"id": "city", "type": "svg", "asset": "city", "at": [0, 0], "size": [1000, 562.5], "classStyle": {"street": {"stroke": "bpGrid", "strokeWidth": 0.6}, "block": {"fill": "#0b2233"}, "hero-block": {"fill": "cyan"}, "route": {"stroke": "none"}}},
     "flow": {"paths": {"asset": "city", "elements": ["r0", "r1", "r2", "r3", "r4", "r5", "r6", "r7"]}, "speed": 40, "spacing": 5, "pulse": {"size": 0.9, "halo": 2, "tail": 0.04, "colors": ["cyan", "teal", "violet"]}},
     "unitsPerWorld": 0.0116, "anchor": [500, 281], "visible": [3e-4, 1.2e-1]},
    {"node": {"id": "region", "type": "svg", "asset": "region", "at": [0, 0], "size": [1000, 562.5], "classStyle": {"light": {"fill": "amber", "opacity": 1.0}, "road": {"stroke": "#1d4a66", "strokeWidth": 0.8}}},
     "unitsPerWorld": 0.000232, "anchor": [500, 281], "visible": [2e-5, 3e-3]},
    {"ref": "earth", "unitsPerWorld": 9.3e-6, "anchor": [500, 290], "visible": [0, 1e-4], "after": "hold"}
  ],
  "fade": 0.35}

heartbeat = {"id": "heartbeat", "type": "shape", "shape": "ring", "space": "frame", "time": [37.0, 38.4], "center": [500, 290], "stroke": "amber", "strokeWidth": 1.5,
             "radius": [[37.0, 4], [38.3, 90, "out"]], "tracks": {"opacity": [[37.0, 1], [38.3, 0]]}}

ENG = {"ln": {"stroke": "electron", "strokeWidth": 1.4, "fill": "none"}, "acc": {"stroke": "electron", "strokeWidth": 1.6, "fill": "electron", "fillOpacity": 0.15}}
steam = {"id": "engines-physical", "type": "instance", "space": "frame", "time": [39.6, 49.4], "asset": "engine-steam", "count": 8, "size": [96, 66], "classStyle": ENG,
         "layout": {"grid": {"origin": [40, 50], "cols": 4, "rows": 2, "step": [104, 92]}},
         "birthTimes": [39.6, 40.6, 41.3, 41.3, 41.9, 41.9, 41.9, 41.9],
         "stagger": {"tracks": {"opacity": [[0, 0], [0.3, 1]], "scale": [[0, 0.6], [0.35, 1, "back"]]}},
         "parts": {"wheel": {"origin": [118, 55], "tracks": {"rotation": {"loop": {"period": 1.2, "keys": [[0, 0], [1, 360, "linear"]]}}}},
                   "piston": {"tracks": {"x": {"loop": {"period": 1.2, "keys": [[0, 0], [0.5, 36], [1, 0]]}}}}},
         "tracks": {"opacity": [[46.7, 1], [47.6, 0]]}}
COG = {"ln": {"stroke": "cyan", "strokeWidth": 1.0, "fill": "none", "opacity": 0.7}, "acc": {"stroke": "cyan", "strokeWidth": 1.2, "fill": "teal", "fillOpacity": 0.6}}
cog = {"id": "engines-cognitive", "type": "instance", "space": "frame", "time": [42.9, 49.4], "asset": "engine-cognitive", "count": 16, "size": [72, 60], "classStyle": COG,
       "layout": {"grid": {"origin": [560, 36], "cols": 5, "rows": 4, "step": [80, 66]}},
       "birthTimes": [42.9, 43.6, 44.2, 44.2, 44.8, 44.8, 44.8, 44.8, 45.3, 45.3, 45.3, 45.3, 45.3, 45.3, 45.3, 45.3],
       "stagger": {"tracks": {"opacity": [[0, 0], [0.3, 1]], "scale": [[0, 0.6], [0.35, 1, "back"]]}},
       "parts": {**{f"n{i}": {"tracks": {"fillOpacity": {"loop": {"period": 0.8, "phase": T(i / 12), "keys": [[0, 0.25], [0.5, 1], [1, 0.25]]}}}} for i in range(12)}},
       "tracks": {"opacity": [[46.7, 1], [47.6, 0]]}}
power_labels = [text("label-physical", "power.physical", "mono", 11, "electron", [212, 252], [40.0, 49.4], reveal=WORDS, spacing=0.12, space="frame", opacity=[[46.7, 1], [47.4, 0]]),
                text("label-cognitive", "power.cognitive", "mono", 11, "cyan", [760, 318], [43.2, 49.4], reveal=WORDS, spacing=0.12, space="frame", opacity=[[46.7, 1], [47.4, 0]])]
fall = {"id": "hero-fall", "type": "shape", "shape": "dot", "space": "frame", "time": [47.4, 49.4], "radius": 2.8, "fill": "white", "halo": {"radius": 16, "color": "amber"},
        "at": [500, 220], "tracks": {"y": [[47.4, 0], [49.4, 420, "in"]], "opacity": [[47.4, 0], [47.6, 1]], "scale": [[47.4, 1.6], [49.4, 1.0]]}, "streak": {"factor": 0.07, "max": 110}}
blackout = {"id": "blackout", "type": "shape", "shape": "rect", "space": "frame", "at": [0, 0], "size": [1000, 562.5], "fill": "black", "time": [47.0, 49.4], "tracks": {"opacity": [[47.0, 0], [47.7, 1]]}}

bg = {"id": "blueprint", "type": "shape", "shape": "grid", "space": "world", "time": [0, 36.5], "rect": [-2000, -1600, 7200, 3800], "step": 20, "fill": "bp0", "line": {"color": "cyan", "alpha": 0.06, "width": 0.5},
      "tracks": {"opacity": [[0, 0], [1.0, 1], [32.6, 1], [33.6, 0]]}}
bgflat = {"id": "space-bg", "type": "shape", "shape": "rect", "space": "frame", "at": [0, 0], "size": [1000, 562.5], "fill": "bp0", "time": [0, 49.4]}

scenes = [
  {"id": "persistent", "time": [0, 49.4], "nodes": [bgflat, bg, world_group]},
  {"id": "s-zoom", "time": [31.8, 49.4], "nodes": [zoomstack, sphere, heartbeat]},
  {"id": "s-engines", "time": [39.4, 49.4], "nodes": [steam, cog] + power_labels},
  {"id": "s-dive", "time": [46.7, 49.4], "nodes": [blackout, fall]}
]
unit = {"id": "u2-work", "title": "Unit 2 · Tokens at work", "duration": 49.4, "copy": "assets/copy.json",
  "assets": {"circuit": {"src": "assets/svg/circuit-tokens.svg", "kind": "svg"}, "circuit-e": {"src": "assets/svg/circuit-electric.svg", "kind": "svg"},
             "device-search": {"src": "assets/svg/device-search.svg", "kind": "svg"}, "device-voice": {"src": "assets/svg/device-voice.svg", "kind": "svg"},
             "device-speechbank": {"src": "assets/svg/device-speechbank.svg", "kind": "svg"}, "device-searchbank": {"src": "assets/svg/device-searchbank.svg", "kind": "svg"},
             "device-translate": {"src": "assets/svg/device-translate.svg", "kind": "svg"}, "mini-wave": {"src": "assets/svg/mini-wave.svg", "kind": "svg"},
             "mini-search": {"src": "assets/svg/mini-search.svg", "kind": "svg"}, "text-line": {"src": "assets/svg/text-line.svg", "kind": "svg"},
             "load-bulb": {"src": "assets/svg/load-bulb.svg", "kind": "svg"}, "load-motor": {"src": "assets/svg/load-motor.svg", "kind": "svg"},
             "load-heater": {"src": "assets/svg/load-heater.svg", "kind": "svg"}, "load-radio": {"src": "assets/svg/load-radio.svg", "kind": "svg"},
             "building": {"src": "assets/svg/building.svg", "kind": "svg"}, "city": {"src": "assets/svg/city.svg", "kind": "svg"}, "region": {"src": "assets/svg/region.svg", "kind": "svg"},
             "engine-steam": {"src": "assets/svg/engine-steam.svg", "kind": "svg"}, "engine-cognitive": {"src": "assets/svg/engine-cognitive.svg", "kind": "svg"},
             "landmask": {"src": "assets/img/landmask.png", "kind": "mask", "requestedFrom": "ChatGPT (A5)", "fallback": "assets/img/landmask-fallback.png"},
             "copy": {"src": "assets/copy.json", "kind": "copy"}, "audio-spec": {"src": "assets/audio-spec.json", "kind": "audioSpec"}},
  "cues": cues, "camera": camera, "audio": audio, "duck": duck, "scenes": scenes,
  "post": {"vignette": {"amount": 0.32, "radius": 0.8}, "grain": {"amount": 0.035}}}
json.dump(unit, open('/home/claude/hadosh-production-contexts/cut/units/02-work/unit.json', 'w'), ensure_ascii=False, indent=1)
print('ok')
