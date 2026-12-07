"""Unit 3 - ORIGIN. Place: the right end of the bench is the model-maker's own reading corner: the desk lamp, the 2017
paper, a phone, and the book shelf on the wall above. Real scale (metres); tokens here are 1.5-3 cm tiles."""
from common import at, start, end, k, CARD, pcard

PX, PZ = 2.3, 0.06          # the paper
def d3():
    o = []
    LX, LZ = 1.98, -0.25
    o.append({"id": "lamp", "type": "group", "p": [LX, 0, LZ], "children": [
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.09, 0.1, 0.025, 48]}, "p": [0, 0.012, 0], "castShadow": True, "mat": {"color": "#2b4a5c", "metalness": 0.3, "roughness": 0.35}},
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.012, 0.012, 0.5, 16]}, "p": [0.06, 0.25, 0.04], "r": [10, 0, -14], "castShadow": True, "mat": {"color": "#2b4a5c", "metalness": 0.3, "roughness": 0.35}},
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.012, 0.012, 0.42, 16]}, "p": [0.24, 0.5, 0.17], "r": [55, 0, -60], "castShadow": True, "mat": {"color": "#2b4a5c", "metalness": 0.3, "roughness": 0.35}},
        {"type": "mesh", "geo": {"type": "cone", "args": [0.09, 0.14, 48, 1, True]}, "p": [0.42, 0.56, 0.3], "r": [-30, 0, 35], "castShadow": True, "mat": {"color": "#2b4a5c", "metalness": 0.3, "roughness": 0.35, "side": "double"}},
        {"type": "mesh", "geo": {"type": "sphere", "args": [0.032, 24, 16]}, "p": [0.43, 0.52, 0.31], "mat": {"type": "basic", "color": "#fff1d0"}}]})
    o.append({"id": "paper", "type": "mesh", "geo": {"type": "plane", "args": [0.21, 0.297]}, "r": [-90, 0, 8], "p": [PX, 0.0015, PZ], "receiveShadow": True, "mat": {"map": "paper2017", "roughness": 0.9, "color": "#c9c3b6"}})
    o.append({"type": "mesh", "geo": {"type": "plane", "args": [0.21, 0.297]}, "r": [-90, 0, -6], "p": [PX + 0.19, 0.001, PZ - 0.07], "receiveShadow": True, "mat": {"map": "paperPage", "roughness": 0.9, "color": "#c9c3b6"}})
    o.append({"id": "grail", "type": "mesh", "geo": {"type": "lathe", "points": [[0, 0], [0.045, 0], [0.045, 0.006], [0.012, 0.014], [0.009, 0.06], [0.014, 0.075], [0.045, 0.095], [0.05, 0.14], [0.046, 0.142], [0.04, 0.1], [0.01, 0.08], [0, 0.08]], "segments": 64},
              "p": [2.05, 0.735, -0.48], "castShadow": True, "mat": {"color": "#d6a64a", "metalness": 1.0, "roughness": 0.22}})
    # the trail: the fibre from the globe end of the bench ends at the paper
    t_trail = at('N23', 'trail')
    tr_pts = [[1.72, 0.004, 0.12], [1.9, 0.004, 0.2], [2.1, 0.004, 0.18], [2.22, 0.004, 0.12], [2.26, 0.004, 0.08]]
    o.append({"type": "stream", "seed": 8, "count": 40, "height": 0.012, "speed": 0.2, "glow": 0.2, "points": tr_pts, "spread": [0.004, 0.002], "words": ["the", "token", "stream", "every", "month", "words", "work", "search", "answer"],
              "tracks": {"p.opacity": [k(0, 0), k(t_trail - 0.4, 0), k(t_trail + 0.3, 1), k(start('N24') + 1, 1), k(start('N24') + 1.6, 0)]}})
    t_title = at('N23', 'Attention')
    o.append({"type": "mesh", "geo": {"type": "plane", "args": [0.19, 0.022]}, "r": [-90, 0, 8], "p": [PX - 0.0152, 0.0025, PZ - 0.1084],
              "mat": {"type": "basic", "color": "#ffb347", "transparent": True, "opacity": 0.35, "blending": "add", "depthWrite": False},
              "tracks": {"s": [k(0, [0.001, 1, 1]), k(t_title - 0.1, [0.001, 1, 1]), k(at('N23', 'Need') + 0.3, [1, 1, 1], 'inOut')], "opacity": [k(0, 0), k(t_title - 0.1, 0), k(t_title, 1), k(start('N24') + 1.0, 1), k(start('N24') + 1.5, 0)]}})
    o.append({"type": "tiles", "p": [PX + 0.17, 0.02, PZ + 0.1], "height": 0.03, "enter": "drop", "dropH": 2, "glow": 0.15, "words": [{"w": "2017", "at": at('N23', 'twenty') - 0.15}], "outAt": end('N24'), "outDur": 0.5, "outDy": -0.6})
    t_u, t_t, t_g = at('N24', 'understand'), at('N24', 'translate'), at('N24', 'holy')
    o.append({"type": "tiles", "p": [PX - 0.04, 0.05, PZ - 0.08], "height": 0.03, "gap": 0.012, "enter": "rise", "dur": 0.5, "glow": 0.2,
              "words": [{"w": "understand", "at": t_u - 0.2}, {"w": "and", "at": t_t - 0.3}, {"w": "translate", "at": t_t - 0.15}, {"w": "language", "at": at('N24', 'language') - 0.15}],
              "outAt": start('N25') + 0.3, "outDur": 0.5, "outDy": -1.2,
              "tracks": {"p": [k(0, [PX - 0.04, 0.05, PZ - 0.08]), k(t_g - 0.3, [PX - 0.04, 0.05, PZ - 0.08]), k(t_g + 0.8, [2.1, 0.62, -0.35], 'inOutSine')]}})
    # the phone: keyboard suggestions
    t_ph = at('N25', 'phone'); t_sug = at('N25', 'suggests')
    o.append({"id": "phone", "type": "group", "p": [PX + 0.2, 0.0, PZ + 0.16], "r": [0, -18, 0], "children": [
        {"type": "mesh", "geo": {"type": "roundbox", "args": [0.075, 0.008, 0.155, 0.006]}, "p": [0, 0.004, 0], "castShadow": True, "mat": {"color": "#1d1e21", "roughness": 0.3, "metalness": 0.4}},
        {"type": "screen", "p": [0, 0.0085, 0], "r": [-90, 0, 0], "size": [0.068, 0.146], "w": 680, "h": 1460, "bg": "#f6f4ef", "radius": 50, "brightness": "#ffffff",
         "ops": [{"op": "rect", "x": 40, "y": 160, "w": 600, "h": 120, "r": 50, "fill": "#e3dccf"},
                 {"op": "text", "text": "I'll meet you at the", "x": 70, "y": 245, "font": "600 62px Inter", "fill": "#1c1a16", "at": t_ph - 0.3, "type": 30},
                 {"op": "rect", "x": 0, "y": 900, "w": 680, "h": 110, "fill": "#d9d3c7", "at": t_sug - 0.4},
                 {"op": "text", "text": "station", "x": 113, "y": 972, "align": "center", "font": "700 58px Inter", "fill": "#b5520f", "at": t_sug - 0.3},
                 {"op": "text", "text": "office", "x": 340, "y": 972, "align": "center", "font": "600 58px Inter", "fill": "#1c1a16", "at": t_sug - 0.2},
                 {"op": "text", "text": "park", "x": 567, "y": 972, "align": "center", "font": "600 58px Inter", "fill": "#1c1a16", "at": t_sug - 0.1},
                 {"op": "rect", "x": 0, "y": 1010, "w": 680, "h": 450, "fill": "#cfc8bb", "at": t_sug - 0.4}]}]})
    # next-word candidates beside a sentence of tiles
    t_pw = start('N26'); t_way = at('N26', 'way')
    sent = ["every", "token", "goes", "to"]
    o.append({"id": "sentence", "type": "tiles", "p": [PX - 0.04, 0.012, PZ + 0.2], "r": [-62, 0, 0], "height": 0.03, "gap": 0.008, "enter": "drop", "dur": 0.5, "dropH": 1.6, "glow": 0.15,
              "words": [{"w": w, "at": t_pw - 0.2 + i * 0.09} for i, w in enumerate(sent)] + [{"w": "work", "at": t_way - 0.05, "glow": 0.4}], "outAt": end('N26') + 0.4, "outDur": 0.5, "outDy": 0.6})
    for i, (w, pr) in enumerate([("work", 0.62), ("waste", 0.21), ("sleep", 0.09)]):
        o.append({"type": "tiles", "p": [PX + 0.16, 0.09 - i * 0.04, PZ + 0.18], "height": 0.028, "enter": "pop", "glow": 0.35 if i == 0 else 0.1,
                  "words": [{"w": w, "at": at('N26', 'next') + 0.1 + i * 0.12}], "outAt": t_way + 0.5 if i == 0 else t_way + 0.25, "outDur": 0.4, "outDy": -0.8})
        o.append({"type": "mesh", "geo": {"type": "box", "args": [0.12, 0.014, 0.006]}, "p": [PX + 0.215 + 0.06 * pr, 0.09 - i * 0.04, PZ + 0.18], "mat": {"color": "#e88a2a", "roughness": 0.4},
                  "tracks": {"s": [k(0, [0.001, 1, 1]), k(at('N26', 'next') + 0.15 + i * 0.12, [0.001, 1, 1]), k(at('N26', 'next') + 0.6 + i * 0.12, [pr, 1, 1], 'out')], "opacity": [k(0, 1), k(t_way + 0.3, 1), k(t_way + 0.7, 0)]}})
    # the architecture rises from the paper: a stack of attention layers
    t_arch = at('N27', 'architecture')
    o.append({"id": "layers", "type": "inst", "p": [PX, 0.006, PZ - 0.06], "layout": {"grid": [1, 6, 1], "spacing": [1, 0.034, 1]}, "size": [0.17, 0.026, 0.1], "order": "y",
              "geo": {"type": "roundbox", "args": [1, 1, 1, 0.08]}, "castShadow": True,
              "mat": {"type": "phys", "color": "#f2b060", "emissive": "#ff8a20", "emissiveIntensity": 0.05, "roughness": 0.12, "clearcoat": 1.0, "transparent": True, "opacity": 0.93},
              "tracks": {"p.reveal": [k(0, 0), k(at('N27', 'built') - 0.1, 0), k(t_arch + 0.6, 1, 'inOut')],
                         "p": [k(0, [PX, 0.006, PZ - 0.06]), k(end('N27') + 0.2, [PX, 0.006, PZ - 0.06]), k(start('N28') + 0.4, [PX + 0.02, 0.006, PZ - 0.2], 'inOut')],
                         "emissive": [k(0, 0.05), k(at('N31', 'Transformer'), 0.05), k(at('N31', 'born'), 0.45), k(end('N31') + 0.5, 0.25)]}})
    # attention: earlier words that matter get the thick arcs to the next word
    t_e = at('N28', 'earlier')
    row2 = ["the", "cat", "sat", "on", "the"]
    o.append({"id": "row2", "type": "tiles", "p": [PX - 0.02, 0.012, PZ + 0.2], "r": [-62, 0, 0], "height": 0.03, "gap": 0.008, "enter": "drop", "dur": 0.45, "dropH": 1.6, "glow": 0.15,
              "words": [{"w": w, "at": start('N28') - 0.1 + i * 0.08} for i, w in enumerate(row2)] + [{"w": "mat", "at": at('N28', 'predicting') - 0.1, "glow": 0.4}], "outAt": end('N28') + 0.3, "outDur": 0.5, "outDy": 0.6})
    o.append({"type": "arcs", "p": [PX - 0.02, 0.012, PZ + 0.2], "r": [-62, 0, 0], "anchorTiles": "row2", "toIndex": 5, "mat": {"blending": "add", "depthWrite": False},
              "arcs": [{"fromIndex": i, "at": t_e + 0.1 + (4 - i) * 0.08, "dur": 0.6, "width": 0.0012 + 0.0045 * w, "height": 0.05 + 0.05 * (5 - i) / 5, "up": [0, 0.47, 0.88], "color": "#ff9a2a", "opacity": 0.35 + 0.65 * w}
                       for i, w in enumerate([0.2, 0.9, 0.7, 0.4, 0.3])],
              "tracks": {"p.opacity": [k(0, 1), k(end('N28') + 0.2, 1), k(end('N28') + 0.6, 0)]}})
    # boat -> dock, horse -> post
    t_fin = start('N29'); t_b = at('N29', 'boat', 2); t_ch = at('N29', 'Change'); t_h = at('N29', 'horse')
    row3 = [("I", None), ("tied", None), ("my", None), ("boat", "horse"), ("at", None), ("the", None)]
    o.append({"id": "row3", "type": "tiles", "p": [PX - 0.04, 0.012, PZ + 0.2], "r": [-62, 0, 0], "height": 0.032, "gap": 0.008, "enter": "drop", "dur": 0.45, "dropH": 1.6, "glow": 0.15, "flipDur": 0.5,
              "words": [{"w": w, "at": t_fin + 0.4 + i * 0.12, **({"to": to, "flipAt": t_ch + 0.1} if to else {})} for i, (w, to) in enumerate(row3)] + [{"w": "dock", "to": "post", "at": t_b + 0.2, "flipAt": t_h + 0.1, "glow": 0.4}],
              "outAt": end('N29') + 0.4, "outDur": 0.5, "outDy": 0.6})
    o.append({"type": "arcs", "p": [PX - 0.04, 0.012, PZ + 0.2], "r": [-62, 0, 0], "anchorTiles": "row3", "toIndex": 6, "mat": {"blending": "add", "depthWrite": False},
              "arcs": [{"fromIndex": 3, "at": t_b - 0.1, "dur": 0.5, "width": 0.006, "height": 0.08, "up": [0, 0.47, 0.88], "color": "#ff9a2a"}],
              "tracks": {"p.opacity": [k(0, 1), k(end('N29') + 0.2, 1), k(end('N29') + 0.6, 0)]}})
    # translation records: one word in three languages
    t_tr = at('N30', 'translation'); t_g2 = at('N30', 'German'); t_f = at('N30', 'French')
    o.append({"type": "tiles", "p": [PX - 0.12, 0.05, PZ + 0.12], "height": 0.04, "gap": 0.02, "enter": "pop", "glow": 0.2,
              "words": [{"w": "boat", "at": t_tr - 0.1}, {"w": "Boot", "at": t_g2 - 0.05}, {"w": "bateau", "at": t_f - 0.05}], "outAt": end('N30') + 0.4, "outDur": 0.4, "outDy": 1.0})
    # the Transformer is born, fed by the shelf of books
    t_tf = at('N31', 'Transformer')
    o.append({"type": "text3d", "text": "Transformer", "font": "display", "size": 0.045, "depth": 0.01, "p": [PX + 0.02, 0.25, PZ - 0.2], "castShadow": True,
              "mat": {"color": "#f2a740", "emissive": "#ff8a20", "emissiveIntensity": 0.1, "roughness": 0.25},
              "tracks": {"p.reveal": [k(0, 0), k(t_tf - 0.1, 0), k(t_tf + 0.8, 1, 'linear')], "opacity": [k(0, 1), k(end('N32') + 0.4, 1), k(end('N32') + 1.0, 0)]}})
    for j in range(4):
        o.append({"type": "stream", "seed": 200 + j, "count": 46, "height": 0.014, "speed": 0.35, "glow": 0.25,
                  "points": [[2.2 + 0.25 * j, 0.88, -0.45], [2.25 + 0.12 * j, 0.6, -0.3], [PX + 0.02, 0.3, PZ - 0.2], [PX + 0.02, 0.12, PZ - 0.2]], "spread": [0.02, 0.01],
                  "words": ["words", "books", "text", "language", "pages", "letters", "stories", "news", "code", "speech"],
                  "tracks": {"p.opacity": [k(0, 0), k(at('N31', 'built') - 0.4, 0), k(at('N31', 'vast'), 1), k(end('N31') + 1.5, 1), k(end('N31') + 2.2, 0)]}})
    # camera (metres)
    pos = [k(start('N23') - 0.6, [1.95, 0.32, 0.7], 'inOutSine'), k(at('N23', 'paper') - 0.2, [2.3, 0.36, 0.42], 'inOutSine'), k(t_title - 0.2, [PX + 0.02, 0.28, 0.2], 'inOutSine'), k(end('N23') + 0.3, [PX + 0.02, 0.27, 0.19], 'linear'),
           k(t_u - 0.3, [2.35, 0.3, 0.45], 'inOutSine'), k(t_g + 0.3, [2.25, 0.4, 0.55], 'inOutSine'), k(end('N24') + 0.3, [2.25, 0.42, 0.56], 'linear'),
           k(t_ph - 0.3, [PX + 0.24, 0.2, 0.33], 'inOutSine'), k(end('N25') + 0.1, [PX + 0.24, 0.19, 0.32], 'linear'),
           k(t_pw + 0.2, [PX + 0.06, 0.22, 0.62], 'inOutSine'), k(end('N26'), [PX + 0.06, 0.22, 0.6], 'linear'),
           k(t_arch - 0.4, [PX + 0.05, 0.32, 0.5], 'inOutSine'), k(end('N27') + 0.2, [PX + 0.05, 0.32, 0.48], 'linear'),
           k(t_e - 0.2, [PX - 0.03, 0.22, 0.6], 'inOutSine'), k(end('N30') + 0.1, [PX - 0.03, 0.22, 0.58], 'linear'),
           k(t_tf + 0.1, [PX + 0.0, 0.36, 0.6], 'inOutSine'), k(end('N31') + 0.6, [PX - 0.15, 0.5, 0.8], 'inOutSine')]
    tgt = [k(start('N23') - 0.6, [1.9, 0.05, 0.1], 'inOutSine'), k(at('N23', 'paper') - 0.2, [PX, 0.01, PZ], 'inOutSine'), k(t_title - 0.2, [PX - 0.01, 0.0, PZ - 0.1], 'inOutSine'), k(end('N23') + 0.3, [PX - 0.01, 0.0, PZ - 0.1], 'linear'),
           k(t_u - 0.3, [PX - 0.04, 0.05, PZ - 0.08], 'inOutSine'), k(t_g + 0.3, [2.08, 0.6, -0.4], 'inOutSine'), k(end('N24') + 0.3, [2.08, 0.62, -0.42], 'linear'),
           k(t_ph - 0.3, [PX + 0.2, 0.005, PZ + 0.16], 'inOutSine'), k(end('N25') + 0.1, [PX + 0.2, 0.005, PZ + 0.16], 'linear'),
           k(t_pw + 0.2, [PX + 0.06, 0.03, PZ + 0.17], 'inOutSine'), k(end('N26'), [PX + 0.06, 0.03, PZ + 0.17], 'linear'),
           k(t_arch - 0.4, [PX, 0.1, PZ - 0.06], 'inOutSine'), k(end('N27') + 0.2, [PX, 0.1, PZ - 0.06], 'linear'),
           k(t_e - 0.2, [PX - 0.03, 0.05, PZ + 0.15], 'inOutSine'), k(end('N30') + 0.1, [PX - 0.03, 0.05, PZ + 0.15], 'linear'),
           k(t_tf + 0.1, [PX + 0.02, 0.18, PZ - 0.2], 'inOutSine'), k(end('N31') + 0.6, [PX + 0.1, 0.3, -0.3], 'inOutSine')]
    C = lambda *a, **kw: o.append(pcard(a[0], a[1], pos, tgt, *a[2:], **kw))
    C("c_2017", "2017", at('N23', 'twenty') - 0.1, end('N23') + 0.3, sx=0.5, sy=0.4, d=0.22, rel=0.05, ink="#8a3f06")
    C("c_grail", "the holy grail:\nunderstand and translate", t_g - 0.1, end('N24') + 0.3, sx=-0.42, sy=-0.42, d=0.35, rel=0.04)
    C("c_keyboard", "your keyboard predicts\nthe next word", t_sug - 0.2, end('N25') + 0.2, sx=-0.45, sy=0.38, d=0.25, rel=0.04)
    C("c_attn", "attention: which earlier words matter", t_e, end('N28') + 0.3, sy=0.45, d=0.35, rel=0.038)
    C("c_records", "English → German, English → French:\nnew records", t_tr, end('N30') + 0.3, sy=0.42, d=0.35, rel=0.036)
    return o, pos, tgt, []
