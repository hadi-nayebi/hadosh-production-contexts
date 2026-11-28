#!/usr/bin/env python3
"""Authoring aid (not in the branch): writes Unit 4 unit.json. The JSON is the record."""
import json
M = "../../assets/audio/narration/master.wav"
audio = [{"id": "L24", "asset": M, "at": 1.0, "from": 119.951, "to": 128.586, "gain_dB": 0, "fadeIn": 0.01, "fadeOut": 0.02, "bus": "voice"},
         {"id": "L25", "asset": M, "at": 9.626, "from": 128.866, "to": 139.426, "gain_dB": 0, "fadeIn": 0.01, "fadeOut": 0.05, "bus": "voice"},
         {"id": "fx", "asset": "assets/audio/fx.wav", "at": 0, "gain_dB": -12, "bus": "fx"},
         {"id": "music", "asset": "assets/audio/music.wav", "at": 0, "gain_dB": -24, "fadeOut": 1.2, "bus": "music"}]
duck = [{"bus": "music", "under": "voice", "depth_dB": -12, "attack": 0.08, "release": 0.6, "threshold_dB": -40}]
cues = {"L24": 1.009, "L24.learn": 2.609, "L24.jobs": 5.769, "L24.end": 9.529, "L25": 10.2, "L25.range": 12.14, "L25.intuition": 14.78, "L25.use": 17.44, "L25.live": 18.6, "L25.end": 19.82,
        "erase": 20.2, "title": 21.3, "end": 23.6, "_note": "Phrase cues from the master pause map; .live estimated."}
camera = {"x": [[0, 500], [23.6, 500]], "y": [[0, 618.75], [0.5, 618.75], [1.5, 281, "inout"], [9.9, 281], [10.9, 560, "inout"], [23.6, 560]], "zoom": [[0, 1.0], [23.6, 1.0]],
          "_note": "Opens on the lower board so the chalk rail is in frame, then tilts up to the first line of writing."}
CHALK = {"width": 1.8, "color": "chalk", "roughness": 0.35, "grain": 0.55, "substrokes": 3, "seed": 4402}
TIP = {"emitter": {"rate": 60, "life": 0.6, "size": [0.6, 1.4], "color": "chalk", "alpha": 0.5, "gravity": 30}}
def stroke(id, el, t0, t1, ease="inout", **kw):
    n = {"id": id, "type": "path", "space": "world", "time": [t0, 23.6], "source": {"asset": "chalk", "element": el}, "draw": [[t0, 0], [t1, 1, ease]], "brush": CHALK, "tip": TIP,
         "tracks": {"opacity": [[20.2, 1], [21.2, 0]]}}
    n.update(kw); return n
def write(id, copy, size, at, t0, cps=14, weight=300, align="left", color="chalk"):
    return {"id": id, "type": "text", "space": "world", "copy": copy, "font": "chalk", "weight": weight, "size": size, "color": color, "at": at, "align": align, "time": [t0, 23.6],
            "reveal": {"mode": "write", "cps": cps, "grain": 0.5, "tip": TIP}, "tracks": {"opacity": [[20.2, 1], [21.2, 0]]}}
nodes = [
  write("heading", "heading", 30, [110, 90], 1.35, cps=10),
  stroke("box-left", "box-left", 2.6, 3.5),
  write("left-title", "left.title", 16, [150, 214], 3.0, cps=16),
  write("left-example", "left.example", 13, [140, 262], 3.7, cps=20),
  stroke("arrow-small", "arrow-small", 4.6, 4.8),
  write("left-answer", "left.answer", 13, [304, 262], 4.8, cps=12),
  stroke("arrow-mid", "arrow-mid", 4.9, 5.5), stroke("arrow-mid-head", "arrow-mid-head", 5.5, 5.65),
  stroke("box-right", "box-right", 5.8, 6.6),
  stroke("loop", "loop", 6.6, 7.3), stroke("loop-arrows", "loop-arrows", 7.3, 7.5)] + \
  [write(f"loop-node-{i}", ["loop.nodes", i], 11, at, 7.5 + i * 0.3, cps=14, align="center") for i, at in enumerate([[770, 193], [830, 250], [770, 307], [708, 250]])] + [
  stroke("icon-file", "icon-file", 8.7, 8.95), stroke("icon-terminal", "icon-terminal", 8.95, 9.2), stroke("icon-globe", "icon-globe", 9.2, 9.45), stroke("icon-check", "icon-check", 9.45, 9.6),
  write("right-caption", "right.caption", 14, [770, 360], 8.0, cps=16, align="center"),
  write("arrow-label", "arrow.label", 13, [500, 226], 8.4, cps=14, align="center"),
  stroke("timeline", "timeline", 10.3, 11.6, ease="linear")] + \
  [stroke(f"tick-{i}", f"tick-{i}", 12.14 + i * 0.42, 12.24 + i * 0.42) for i in range(5)] + \
  [write(f"year-{i}", ["timeline.years", i], 13, [x, 578], 12.2 + i * 0.42, cps=24, align="center") for i, x in enumerate([120, 300, 500, 690, 880])] + \
  [write(f"name-{i}", ["timeline.names", i], 11, [x, 628], 12.35 + i * 0.42, cps=28, align="center", color="chalkDim") for i, x in enumerate([120, 300, 500, 690, 880])] + [
  stroke("underline", "underline", 14.8, 15.6), stroke("bulb", "bulb", 15.6, 16.4),
  write("promise-use", "promise.use", 20, [300, 720], 17.44, cps=14), stroke("check-1", "check-1", 18.45, 18.6),
  write("promise-live", "promise.live", 20, [300, 770], 18.6, cps=18), stroke("check-2", "check-2", 19.8, 19.95)]
hero = {"id": "hero-chalk", "type": "shape", "shape": "dot", "space": "world", "time": [0, 23.6], "radius": 2.2, "fill": "chalk", "halo": {"radius": 7, "color": "amber"}, "grain": 0.4,
        "tracks": {"x": [[0, 500], [0.4, 500], [1.3, 90, "inout"], [2.5, 110], [2.6, 110, "hold"], [5.7, 650, "inout"], [6.6, 812, "inout"], [10.2, 80, "inout"], [12.14, 120], [14.22, 880, "inout"], [17.3, 300, "inout"], [21.3, 282.03, "inout"]],
                   "y": [[0, 621], [0.4, 621], [1.3, 70, "inout"], [2.5, 165], [5.7, 165, "inout"], [6.6, 250, "inout"], [10.2, 600, "inout"], [14.22, 600], [17.3, 712, "inout"], [21.3, 563.9, "inout"]],
                   "opacity": [[0, 1], [23.0, 1], [23.6, 0]], "scale": [[0, 1], [1.05, 1], [1.25, 1.6], [1.4, 1]]}}
eraser = {"id": "eraser", "type": "follow", "space": "world", "time": [20.2, 21.6], "path": {"asset": "chalk", "element": "eraser-2"}, "progress": [[20.2, 0], [21.2, 1, "inout"]], "offset": [0, 260],
          "child": {"id": "eraser-body", "type": "svg", "asset": "eraser", "size": [90, 36], "classStyle": {"wood": {"fill": "#7a5638"}, "felt": {"fill": "#3b3b3b"}}},
          "wipe": {"reveal": "board", "width": 300, "smear": {"color": "chalk", "alpha": 0.06}}}
title = [{"id": "title", "type": "text", "space": "world", "copy": "title", "font": "chalk", "weight": 600, "size": 44, "color": "chalk", "at": [500, 556], "align": "center", "time": [21.3, 23.6],
          "reveal": {"mode": "write", "cps": 14, "grain": 0.45, "tip": TIP, "skipChar": {"index": 1, "reason": "the hero dot is the decimal point"}}, "tracks": {"opacity": [[22.9, 1], [23.6, 0]]}},
         {"id": "episode", "type": "text", "space": "world", "copy": "episode", "font": "chalk", "weight": 300, "size": 16, "color": "chalkDim", "at": [500, 604], "align": "center", "time": [22.4, 23.6],
          "reveal": {"mode": "write", "cps": 16, "grain": 0.5, "tip": TIP}, "tracks": {"opacity": [[22.9, 1], [23.6, 0]]}}]
board = {"id": "board", "type": "image", "space": "world", "asset": "board", "at": [0, 0], "size": [1000, 900], "time": [0, 23.6], "tracks": {"opacity": [[0, 0], [0.5, 1, "out"]]}}
black = {"id": "black-start", "type": "shape", "shape": "rect", "space": "frame", "at": [0, 0], "size": [1000, 562.5], "fill": "black", "time": [0, 23.6]}
scenes = [{"id": "persistent", "time": [0, 23.6], "nodes": [black, board] + nodes + [eraser] + title + [hero]}]
unit = {"id": "u4-board", "title": "Unit 4 · Words to work", "duration": 23.6, "copy": "assets/copy.json",
        "assets": {"board": {"src": "assets/img/board.jpg", "kind": "image", "requestedFrom": "ChatGPT (A4)", "fallback": "assets/svg/board-fallback.svg"},
                   "chalk": {"src": "assets/svg/chalk-drawings.svg", "kind": "svg"}, "eraser": {"src": "assets/svg/eraser.svg", "kind": "svg"},
                   "copy": {"src": "assets/copy.json", "kind": "copy"}, "audio-spec": {"src": "assets/audio-spec.json", "kind": "audioSpec"}},
        "cues": cues, "camera": camera, "audio": audio, "duck": duck, "scenes": scenes,
        "post": {"vignette": {"amount": 0.3, "radius": 0.85}, "grain": {"amount": 0.05}}}
json.dump(unit, open('/home/claude/hadosh-production-contexts/cut/units/04-board/unit.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(nodes))
