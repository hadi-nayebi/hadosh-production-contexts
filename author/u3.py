"""Units 3-4 - ORIGIN and PROMISE. Place: a study at night, one desk lamp, the 2017 paper on the desk, shelves of books
behind, a window onto the city of Unit 2. Why: the origin story is a paper someone reads; next-word prediction and
attention are acted out by token tiles on the page. Unit 4 stays in the same room as dawn comes up in the window: the
series promise looks forward from where the story began. Hand-over in: the Earth's city lights become the lamp bulb."""
from common import at, end, k, W

DY = 0.76                     # desk top height (m)
def u3():
    T0, T1 = 93.63, 154.42
    o = []
    # ---- room
    o.append({"id": "floor", "type": "mesh", "geo": {"type": "plane", "args": [8, 8]}, "r": [-90, 0, 0], "receiveShadow": True, "mat": {"map": "floorWood", "roughness": 0.6}})
    o.append({"id": "wall", "type": "mesh", "geo": {"type": "plane", "args": [8, 4]}, "p": [0, 2, -0.95], "receiveShadow": True, "mat": {"color": "#5b5048", "roughness": 0.9}})
    o.append({"id": "wallL", "type": "mesh", "geo": {"type": "plane", "args": [6, 4]}, "p": [-2.2, 2, 1.5], "r": [0, 90, 0], "receiveShadow": True, "mat": {"color": "#4c433c", "roughness": 0.9}})
    # window in the back wall (night city, then dawn), with frame and sill
    o.append({"id": "winNight", "type": "mesh", "geo": {"type": "plane", "args": [1.05, 1.25]}, "p": [1.05, 1.62, -0.94], "mat": {"type": "basic", "map": "cityNight"},
              "tracks": {"opacity": [k(0, 1), k(128.6, 1), k(133.5, 0, 'inOut')]}})
    o.append({"id": "winDawn", "type": "mesh", "geo": {"type": "plane", "args": [1.05, 1.25]}, "p": [1.05, 1.62, -0.945], "mat": {"type": "basic", "map": "cityDawn"}})
    for (x, y, w, h) in [(1.05, 2.27, 1.17, 0.06), (1.05, 0.97, 1.17, 0.06), (0.5, 1.62, 0.06, 1.36), (1.6, 1.62, 0.06, 1.36), (1.05, 1.62, 0.03, 1.25), (1.05, 1.62, 1.05, 0.03)]:
        o.append({"type": "mesh", "geo": {"type": "box", "args": [w, h, 0.06]}, "p": [x, y, -0.92], "castShadow": True, "mat": {"color": "#e9e2d6", "roughness": 0.6}})
    # shelves with books on the left of the back wall
    for j, y in enumerate([1.05, 1.45, 1.85, 2.25]):
        o.append({"type": "mesh", "geo": {"type": "box", "args": [1.5, 0.03, 0.3]}, "p": [-0.75, y, -0.8], "castShadow": True, "receiveShadow": True, "mat": {"map": "wood", "roughness": 0.55}})
        o.append({"id": f"shelf{j}", "type": "inst", "p": [-0.75, y + 0.015, -0.8], "seed": 50 + j, "castShadow": True, "receiveShadow": True,
                  "layout": {"grid": [44, 1, 1], "spacing": [0.032, 1, 1], "jitter": [0.004, 0, 0.03]}, "size": [0.028, 0.27, 0.2], "sizeJitter": [0.25, 0.18, 0.1],
                  "palette": ["#6e2a20", "#2b4462", "#37523a", "#7c5f28", "#4f2a42", "#b9ab90", "#1d3149", "#5f361d", "#8f3426", "#2a2a2a"],
                  "geo": {"type": "box", "args": [1, 1, 1]}, "mat": {"color": "#ffffff", "map": "bookSpine", "roughness": 0.75}})
    # desk
    o.append({"id": "desk", "type": "mesh", "geo": {"type": "box", "args": [2.4, 0.05, 1.1]}, "p": [0, DY - 0.025, -0.3], "castShadow": True, "receiveShadow": True, "mat": {"map": "wood", "roughness": 0.45}})
    for x in (-1.12, 1.12):
        o.append({"type": "mesh", "geo": {"type": "box", "args": [0.06, DY - 0.05, 1.0]}, "p": [x, (DY - 0.05) / 2, -0.3], "castShadow": True, "mat": {"map": "wood", "roughness": 0.5}})
    # lamp: base, arm, head; its bulb is the shot's first light
    LX, LZ = -0.62, -0.55
    o.append({"id": "lamp", "type": "group", "p": [LX, DY, LZ], "children": [
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.09, 0.1, 0.025, 48]}, "p": [0, 0.012, 0], "castShadow": True, "mat": {"color": "#1d1f22", "metalness": 0.8, "roughness": 0.3}},
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.012, 0.012, 0.5, 16]}, "p": [0.06, 0.25, 0.04], "r": [10, 0, -14], "castShadow": True, "mat": {"color": "#2a2c30", "metalness": 0.8, "roughness": 0.3}},
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.012, 0.012, 0.42, 16]}, "p": [0.24, 0.5, 0.17], "r": [55, 0, -60], "castShadow": True, "mat": {"color": "#2a2c30", "metalness": 0.8, "roughness": 0.3}},
        {"type": "mesh", "geo": {"type": "cone", "args": [0.09, 0.14, 48, 1, True]}, "p": [0.42, 0.56, 0.3], "r": [-30, 0, 35], "castShadow": True, "mat": {"color": "#22252a", "metalness": 0.7, "roughness": 0.35, "side": "double"}},
        {"id": "bulb", "type": "mesh", "geo": {"type": "sphere", "args": [0.032, 24, 16]}, "p": [0.43, 0.52, 0.31], "mat": {"type": "basic", "color": "#fff1d0"}}]})
    # the paper, a pen, the chalice of the holy grail line on the shelf corner
    o.append({"id": "paper", "type": "mesh", "geo": {"type": "plane", "args": [0.21, 0.297]}, "r": [-90, 0, 8], "p": [0.02, DY + 0.001, -0.18], "receiveShadow": True,
              "mat": {"map": "paper2017", "roughness": 0.85}})
    o.append({"id": "paper2", "type": "mesh", "geo": {"type": "plane", "args": [0.21, 0.297]}, "r": [-90, 0, -6], "p": [0.21, DY + 0.0005, -0.25], "receiveShadow": True, "mat": {"map": "paperPage", "roughness": 0.85}})
    o.append({"type": "mesh", "geo": {"type": "cyl", "args": [0.005, 0.005, 0.14, 12]}, "p": [-0.15, DY + 0.006, -0.08], "r": [90, 0, 70], "castShadow": True, "mat": {"color": "#1b2c4a", "metalness": 0.4, "roughness": 0.3}})
    o.append({"id": "grail", "type": "mesh", "geo": {"type": "lathe", "points": [[0, 0], [0.045, 0], [0.045, 0.006], [0.012, 0.014], [0.009, 0.06], [0.014, 0.075], [0.045, 0.095], [0.05, 0.14], [0.046, 0.142], [0.04, 0.1], [0.01, 0.08], [0, 0.08]], "segments": 64},
              "p": [-0.2, 1.465, -0.75], "castShadow": True, "mat": {"color": "#d6a64a", "metalness": 1.0, "roughness": 0.22}})

    # ---- L18: a thread of tokens comes in at the window and leads to the paper
    t_trail = at('L18', 'trail')
    o.append({"id": "trail", "type": "stream", "seed": 8, "count": 70, "height": 0.022, "speed": 0.22, "glow": 1.1, "faceUp": False,
              "points": [[1.05, 1.55, -0.93], [0.85, 1.1, -0.7], [0.55, DY + 0.05, -0.45], [0.25, DY + 0.02, -0.25], [0.07, DY + 0.012, -0.2]], "spread": [0.01, 0.005],
              "words": ["the", "token", "stream", "every", "month", "words", "work", "search", "answer"],
              "tracks": {"p.opacity": [k(0, 0), k(t_trail - 0.4, 0), k(t_trail + 0.4, 1), k(at('L19', 'By'), 1), k(at('L19', 'By') + 0.8, 0)]}})
    t_title = at('L18', 'Attention')
    o.append({"id": "titleHi", "type": "mesh", "geo": {"type": "plane", "args": [0.19, 0.022]}, "r": [-90, 0, 8], "p": [0.02 - 0.0152, DY + 0.0018, -0.18 - 0.1084],
              "mat": {"type": "basic", "color": "#ffb347", "transparent": True, "opacity": 0.35, "blending": "add", "depthWrite": False},
              "tracks": {"s": [k(0, [0.001, 1, 1]), k(t_title - 0.1, [0.001, 1, 1]), k(at('L18', 'Need') + 0.3, [1, 1, 1], 'inOut')], "opacity": [k(0, 0), k(t_title - 0.1, 0), k(t_title, 1), k(at('L19', 'By') + 0.5, 1), k(at('L19', 'By') + 1.0, 0)]}})
    o.append({"id": "y2017", "type": "tiles", "p": [0.2, DY + 0.035, -0.08], "height": 0.045, "enter": "drop", "dropH": 2, "glow": 0.5,
              "words": [{"w": "2017", "at": at('L18', 'twenty') - 0.15}], "outAt": at('L19', 'By') + 0.4, "outDur": 0.5, "outDy": -0.6})
    # ---- L19: understand / translate rise toward the grail
    t_u, t_t, t_g = at('L19', 'understand'), at('L19', 'translate'), at('L19', 'holy')
    o.append({"id": "goals", "type": "tiles", "p": [-0.05, DY + 0.06, -0.3], "height": 0.045, "gap": 0.02, "enter": "rise", "dur": 0.6, "glow": 0.7,
              "words": [{"w": "understand", "at": t_u - 0.2}, {"w": "and", "at": t_t - 0.35}, {"w": "translate", "at": t_t - 0.15}, {"w": "language", "at": at('L19', 'language') - 0.15}],
              "outAt": at('L20', 'Predicting') - 0.1, "outDur": 0.5, "outDy": -1.2,
              "tracks": {"p": [k(0, [-0.05, DY + 0.06, -0.3]), k(t_g - 0.3, [-0.05, DY + 0.06, -0.3]), k(t_g + 0.8, [-0.12, 1.25, -0.6], 'inOutSine')]}})
    o.append({"id": "grailLight", "type": "mesh", "geo": {"type": "circle", "args": [0.1, 48]}, "p": [-0.2, 1.525, -0.74], "mat": {"type": "basic", "map": "glow", "transparent": True, "blending": "add", "depthWrite": False, "color": "#ffcf7a"},
              "tracks": {"opacity": [k(0, 0), k(t_g - 0.2, 0), k(t_g + 0.4, 1), k(end('L19') + 0.6, 1), k(at('L20', 'Predicting'), 0)], "s": [k(0, 1), k(t_g + 0.4, 1.6)]}})
    # ---- L20: next-word prediction on the desk
    t_p = at('L20', 'Predicting'); t_nx = at('L20', 'next'); t_way = at('L20', 'way')
    sent = ["every", "token", "of", "it", "goes", "to"]
    o.append({"id": "sentence", "type": "tiles", "p": [0.06, DY + 0.02, 0.06], "r": [-62, 0, 0], "height": 0.032, "gap": 0.012, "enter": "drop", "dur": 0.5, "dropH": 1.6, "glow": 0.45,
              "words": [{"w": w, "at": t_p - 0.2 + i * 0.09} for i, w in enumerate(sent)] + [{"w": "work", "at": t_way - 0.05, "glow": 0.9, "hiAt": at('L22', 'predicting'), "hiDur": 1.0}],
              "outAt": end('L22') + 0.5, "outDur": 0.6, "outDy": 0.4})
    # candidates with probability bars, to the right of the blank
    cands = [("work", 0.62), ("waste", 0.21), ("sleep", 0.09)]
    for i, (w, pr) in enumerate(cands):
        o.append({"id": f"cand{i}", "type": "tiles", "p": [0.3, DY + 0.12 - i * 0.055, 0.0], "height": 0.04, "enter": "pop", "glow": 0.4 if i else 0.8,
                  "words": [{"w": w, "at": t_nx + 0.1 + i * 0.12}], "outAt": t_way + 0.6 if i == 0 else t_way + 0.3, "outDur": 0.4, "outDy": -0.8})
        o.append({"id": f"bar{i}", "type": "mesh", "geo": {"type": "box", "args": [0.16, 0.02, 0.01]}, "p": [0.385 + 0.08 * pr, DY + 0.12 - i * 0.055, 0.0],
                  "mat": {"color": "#ff9a3a", "emissive": "#ff7a10", "emissiveIntensity": 0.6},
                  "tracks": {"s": [k(0, [0.001, 1, 1]), k(t_nx + 0.15 + i * 0.12, [0.001, 1, 1]), k(t_nx + 0.6 + i * 0.12, [pr, 1, 1], 'out')],
                             "opacity": [k(0, 1), k(t_way + 0.3, 1), k(t_way + 0.7, 0)]}})
    o.append({"id": "lab_next", "type": "label", "text": "next word?", "height": 0.018, "weight": 600, "color": "#ffd29a", "p": [0.39, DY + 0.165, 0.0], "anchor": "left",
              "tracks": {"p.reveal": [k(0, 0), k(t_nx, 0), k(t_nx + 0.4, 1, 'linear')], "opacity": [k(0, 1), k(t_way + 0.3, 1), k(t_way + 0.7, 0)]}})
    # ---- L21: the architecture rises from the paper: a stack of attention layers
    t_arch = at('L21', 'architecture'); t_att = at('L21', 'attention')
    o.append({"id": "layers", "type": "inst", "p": [0.02, DY + 0.01, -0.2], "layout": {"grid": [1, 6, 1], "spacing": [1, 0.034, 1]}, "size": [0.17, 0.026, 0.1], "order": "y",
              "geo": {"type": "roundbox", "args": [1, 1, 1, 0.08]}, "castShadow": True,
              "mat": {"type": "phys", "color": "#ffd6a0", "emissive": "#ff8a20", "emissiveIntensity": 0.35, "roughness": 0.15, "metalness": 0.0, "transmission": 0.0, "clearcoat": 1.0, "transparent": True, "opacity": 0.92},
              "tracks": {"p.reveal": [k(0, 0), k(at('L21', 'built') - 0.1, 0), k(t_arch + 0.6, 1, 'inOut')],
                         "p": [k(0, [0.02, DY + 0.01, -0.2]), k(end('L21') + 0.2, [0.02, DY + 0.01, -0.2]), k(at('L22', 'It') + 0.3, [0.02, DY + 0.01, -0.36], 'inOut')],
                         "emissive": [k(0, 0.35), k(at('L23', 'Transformer'), 0.35), k(at('L23', 'born'), 1.1), k(end('L23') + 0.5, 0.7)]}})
    o.append({"id": "lab_att", "type": "label", "text": "attention", "height": 0.024, "weight": 600, "color": "#ffd29a", "anchor": "left", "p": [0.14, DY + 0.12, -0.2],
              "tracks": {"p.reveal": [k(0, 0), k(t_att - 0.1, 0), k(t_att + 0.4, 1, 'linear')], "opacity": [k(0, 1), k(at('L22', 'It'), 1), k(at('L22', 'It') + 0.4, 0)]}})
    o.append({"id": "lab_team", "type": "label", "text": "a team at Google", "height": 0.02, "weight": 500, "color": "#f4e9d6", "anchor": "left", "p": [0.14, DY + 0.155, -0.2],
              "tracks": {"p.reveal": [k(0, 0), k(at('L21', 'team') - 0.1, 0), k(at('L21', 'Google') + 0.4, 1, 'linear')], "opacity": [k(0, 1), k(at('L22', 'It'), 1), k(at('L22', 'It') + 0.4, 0)]}})
    # ---- L22: attention arcs from the next word back to the words that matter
    # tile centres of the sentence row, measured the way the tiles builder lays them out (aspect from ink width)
    t_e = at('L22', 'earlier'); t_pay = at('L22', 'pay')
    weights = [0.35, 0.9, 0.1, 0.2, 1.0, 0.45]
    o.append({"id": "attn", "type": "arcs", "p": [0.06, DY + 0.02, 0.06], "r": [-62, 0, 0], "anchorTiles": "sentence", "toIndex": 6,
              "mat": {"blending": "add", "depthWrite": False}, "arcs": [{"fromIndex": i, "weight": w, "at": t_e + 0.1 + (5 - i) * 0.08, "dur": 0.6, "width": 0.0012 + 0.0045 * w, "height": 0.05 + 0.05 * (6 - i) / 6, "up": [0, 0.47, 0.88],
                        "color": "#ffb347", "opacity": 0.35 + 0.65 * w} for i, w in enumerate(weights)],
              "tracks": {"p.opacity": [k(0, 1), k(end('L22') + 0.4, 1), k(end('L22') + 0.9, 0)]}})
    # ---- L23: the Transformer is born from vast collections of text (books feed it)
    t_tf = at('L23', 'Transformer'); t_vast = at('L23', 'vast')
    o.append({"id": "tfTitle", "type": "text3d", "text": "Transformer", "font": "display", "size": 0.05, "depth": 0.012, "p": [0.02, DY + 0.27, -0.36], "castShadow": True,
              "mat": {"color": "#ffd59a", "emissive": "#ff8a20", "emissiveIntensity": 0.6, "roughness": 0.3, "metalness": 0.2},
              "tracks": {"p.reveal": [k(0, 0), k(t_tf - 0.1, 0), k(t_tf + 0.8, 1, 'linear')], "opacity": [k(0, 1), k(128.4, 1), k(129.4, 0)]}})
    for j in range(4):
        y = [1.05, 1.45, 1.85, 2.25][j] + 0.14
        o.append({"id": f"feed{j}", "type": "stream", "seed": 200 + j, "count": 60, "height": 0.016, "speed": 0.35, "glow": 1.2,
                  "points": [[-1.4 + 0.25 * j, y, -0.68], [-0.9 + 0.2 * j, y - 0.05, -0.5], [-0.35, DY + 0.25 + 0.05 * j, -0.38], [0.02, DY + 0.12, -0.36]], "spread": [0.02, 0.01],
                  "words": ["words", "books", "text", "language", "pages", "letters", "stories", "news", "code", "speech"],
                  "tracks": {"p.opacity": [k(0, 0), k(at('L23', 'built') - 0.4, 0), k(t_vast, 1), k(128.6, 1), k(129.6, 0)]}})

    # ---- Unit 4 (dawn): ability grows into ability, then the years
    t_ab = at('L24', 'ability'); t_grew = at('L24', 'grew'); t_ag = at('L24', 'agentic')
    chain = [("next word", at('L24', 'one') - 0.1), ("answer", t_grew), ("translate", t_grew + 0.35), ("summarize", t_grew + 0.7), ("agents", t_ag - 0.1)]
    o.append({"id": "chain", "type": "tiles", "p": [0.0, DY + 0.025, 0.02], "r": [-55, 0, 0], "height": 0.036, "gap": 0.03, "enter": "rise", "dur": 0.55, "glow": 0.5,
              "words": [{"w": w, "at": t, "glow": 0.9 if w == "agents" else 0.5} for w, t in chain], "outAt": at('L25', 'We') + 0.2, "outDur": 0.6, "outDy": 0.6})
    jobs = [("40-page contract", 0), ("shelter notice", 1), ("both bids", 2), ("what comes before", 3)]
    for w, i in jobs:
        o.append({"id": f"job{i}", "type": "tiles", "p": [-0.27 + 0.18 * i, DY + 0.125 + (i % 2) * 0.05, -0.08], "height": 0.034, "enter": "pop", "glow": 0.6,
                  "words": [{"w": w, "at": at('L24', 'doing') + 0.1 * i}], "outAt": at('L25', 'We') + 0.2, "outDur": 0.5, "outDy": 1.2})
    years = list(range(2017, 2027)); t_y0 = at('L25', 'twenty'); t_y1 = at('L25', 'today')
    o.append({"id": "years", "type": "tiles", "p": [0.0, DY + 0.022, 0.12], "r": [-75, 0, 0], "height": 0.036, "gap": 0.014, "enter": "drop", "dur": 0.45, "dropH": 1.4, "glow": 0.45,
              "words": [{"w": str(y), "at": t_y0 - 0.2 + (t_y1 - t_y0 + 0.3) * i / (len(years) - 1), "glow": 0.9 if y in (2017, 2026) else 0.45} for i, y in enumerate(years)]})
    o.append({"id": "lab_today", "type": "label", "text": "today", "height": 0.022, "weight": 600, "color": "#ffd29a", "p": [0.405, DY + 0.07, 0.12],
              "tracks": {"p.reveal": [k(0, 0), k(t_y1, 0), k(t_y1 + 0.3, 1, 'linear')]}})
    t_use = at('L25', 'use'); t_live = at('L25', 'live')
    o.append({"id": "promise", "type": "label", "text": "how to use it\nhow to live through it", "height": 0.075, "weight": 600, "colors": ["#f6ecdc", "#ffc27a"], "bg": "rgba(20,14,10,0.5)", "p": [0.2, 1.42, -0.35], "billboard": True,
              "tracks": {"p.reveal": [k(0, 0), k(t_use - 0.3, 0), k(t_live + 0.6, 1, 'linear')], "opacity": [k(0, 1), k(T1 - 1.5, 1), k(T1 - 0.2, 0)]}})
    o.append({"id": "outflow", "type": "stream", "seed": 18, "count": 110, "height": 0.022, "speed": 0.28, "glow": 1.0,
              "points": [[0.05, DY + 0.03, -0.12], [0.3, DY + 0.12, -0.35], [0.75, 1.25, -0.75], [1.05, 1.6, -0.93], [1.2, 1.8, -1.6]], "spread": [0.03, 0.02],
              "words": ["next", "word", "answer", "translate", "summarize", "agents", "jobs", "2017", "today", "tokens"],
              "tracks": {"p.opacity": [k(0, 0), k(at('L25', 'build') - 0.6, 0), k(at('L25', 'build') + 0.6, 1), k(T1, 1)]}})
    # dust in the lamp beam (ambient layer)
    o.append({"id": "motes", "type": "points", "count": 500, "box": [[-0.8, DY, -0.7], [0.6, 1.6, 0.3]], "size": 1.4, "color": "#ffe6c0", "opacity": 0.45, "drift": 0.02, "rise": 0.01, "riseRange": 0.1, "seed": 5})

    # ---- camera (desk scale, metres)
    B = [LX + 0.43, DY + 0.52, LZ + 0.31]
    pos = [k(T0 - 0.9, [B[0] + 0.05, B[1] - 0.02, B[2] + 0.12]), k(at('L18', 'motion') + 0.3, [0.45, 1.25, 0.75], 'outQuint'),
           k(at('L18', 'paper') - 0.1, [0.42, 1.05, 0.3], 'inOutSine'), k(t_title - 0.2, [0.06, 1.02, 0.02], 'inOutSine'), k(at('L18', 'Need') + 0.5, [0.05, 1.0, 0.0], 'linear'),
           k(at('L19', 'understand') - 0.3, [0.25, 1.05, 0.45], 'inOutSine'), k(t_g + 0.3, [0.05, 1.08, 0.55], 'inOutSine'), k(end('L19') + 0.5, [0.0, 1.1, 0.5], 'linear'),
           k(t_p, [0.12, 1.1, 0.72], 'inOutSine'), k(end('L20'), [0.14, 1.09, 0.69], 'linear'),
           k(t_arch, [0.35, 1.0, 0.45], 'inOutSine'), k(end('L21') + 0.3, [0.3, 1.0, 0.42], 'linear'),
           k(t_e, [0.06, 0.93, 0.6], 'inOutSine'), k(end('L22'), [0.07, 0.925, 0.57], 'linear'),
           k(t_tf + 0.2, [0.05, 1.05, 0.6], 'inOutSine'), k(end('L23') + 0.6, [-0.2, 1.15, 0.85], 'inOutSine'),
           k(at('L24', 'In') + 0.2, [0.0, 1.03, 0.6], 'inOutSine'), k(end('L24') + 0.2, [0.02, 1.02, 0.56], 'inOutSine'),
           k(t_y0 - 0.3, [-0.12, 1.0, 0.62], 'inOutSine'), k(t_y1 + 0.4, [0.28, 1.0, 0.62], 'inOutSine'),
           k(t_use - 0.6, [-0.15, 1.3, 1.25], 'inOutSine'), k(T1, [-0.3, 1.38, 1.75], 'linear')]
    tgt = [k(T0 - 0.9, B), k(at('L18', 'motion') + 0.3, [0.05, DY + 0.05, -0.3], 'outQuint'),
           k(at('L18', 'paper') - 0.1, [0.04, DY, -0.22], 'inOutSine'), k(t_title - 0.2, [0.02, DY, -0.24], 'inOutSine'), k(at('L18', 'Need') + 0.5, [0.02, DY, -0.24], 'linear'),
           k(at('L19', 'understand') - 0.3, [-0.05, DY + 0.08, -0.3], 'inOutSine'), k(t_g + 0.3, [-0.15, 1.2, -0.65], 'inOutSine'), k(end('L19') + 0.5, [-0.15, 1.25, -0.65], 'linear'),
           k(t_p, [0.12, DY + 0.05, 0.0], 'inOutSine'), k(end('L20'), [0.13, DY + 0.05, 0.0], 'linear'),
           k(t_arch, [0.05, DY + 0.09, -0.2], 'inOutSine'), k(end('L21') + 0.3, [0.05, DY + 0.09, -0.2], 'linear'),
           k(t_e, [0.06, DY + 0.05, 0.0], 'inOutSine'), k(end('L22'), [0.06, DY + 0.05, 0.0], 'linear'),
           k(t_tf + 0.2, [0.0, DY + 0.22, -0.36], 'inOutSine'), k(end('L23') + 0.6, [-0.3, 1.2, -0.5], 'inOutSine'),
           k(at('L24', 'In') + 0.2, [0.0, DY + 0.07, -0.06], 'inOutSine'), k(end('L24') + 0.2, [0.0, DY + 0.07, -0.06], 'inOutSine'),
           k(t_y0 - 0.3, [-0.05, DY + 0.03, 0.1], 'inOutSine'), k(t_y1 + 0.4, [0.3, DY + 0.03, 0.1], 'inOutSine'),
           k(t_use - 0.6, [0.45, 1.25, -0.6], 'inOutSine'), k(T1, [0.45, 1.27, -0.6], 'linear')]
    dawn = 130.0
    return {
        "id": "u3-study", "start": T0, "end": T1, "in": {"dur": 0.9, "mode": "light"},
        "scene": {"background": "#0b0a0a", "envIntensity": [k(0, 0.08), k(dawn - 1.5, 0.08), k(dawn + 3.5, 0.35)], "exposure": [k(0, 1.0), k(T1 - 1.2, 1.0), k(T1, 0.0, 'in')]},
        "post": {"bloom": [k(T0 - 1, 1.6), k(T0 + 0.5, 0.45, 'out')], "bloomRadius": 0.5, "bloomThreshold": 0.88, "vignette": 0.5, "grain": 0.035},
        "camera": {"fov": [k(T0, 40), k(at('L18', 'paper'), 36), k(T1, 40)], "position": pos, "target": tgt, "near": 0.005, "far": 50, "shake": {"amp": 0.0015, "freq": 0.3}},
        "lights": [{"type": "spot", "color": "#ffcf8a", "intensity": [k(0, 6.0)][0][1], "angle": 42, "penumbra": 0.7, "decay": 2, "p": [LX + 0.43, DY + 0.5, LZ + 0.31], "target": [0.05, DY, -0.15], "castShadow": True,
                    "shadow": {"size": 2048, "bias": -0.0002, "normalBias": 0.01, "radius": 6}, "tracks": {"intensity": [k(0, 0.55), k(dawn, 0.55), k(dawn + 4, 0.25)]}},
                   {"type": "point", "color": "#ffb36b", "intensity": 0.06, "distance": 3, "p": [LX + 0.43, DY + 0.55, LZ + 0.31]},
                   {"type": "hemi", "color": "#5a6b8a", "ground": "#2a1e16", "intensity": 0.12, "tracks": {"intensity": [k(0, 0.12), k(dawn, 0.12), k(dawn + 4, 0.55)]}},
                   {"type": "dir", "color": "#ffc48a", "intensity": 0.0, "p": [2.5, 2.2, -4.0], "target": [0, DY, 0], "castShadow": True, "shadow": {"area": 2, "size": 2048, "far": 12},
                    "tracks": {"intensity": [k(0, 0), k(dawn, 0), k(dawn + 5, 2.4)]}}],
        "objects": o,
    }
