"""Unit 1 - HOOK. Place: the data-centre miniature on the left of the bench (model scale 1:25, authored in model
metres). Racks line a central nave, yellow fibre trays carry the token stream. Cards on stands carry the words."""
import json
from common import at, start, end, k, Frame, CARD, pcard

F = Frame([-1.4, 0.004, 0.31], 0.04)
OLD = json.load(open('/home/claude/work/words_est.json'))   # the radio lines keep their approved timing
ROWS_X = [-11.2, -8.0, -4.8, 4.8, 8.0, 11.2]
STREAMS_X = [-9.6, -6.4, -3.2, 3.2, 6.4, 9.6]
V = 1.2; Z0 = -17.0
POOL = ("every month Google tokens words search answer voice text document summary language translate contract notice "
        "Spanish bids compared read before scale public written estimate processed work speech billions millions human "
        "the of a to is and in that it for model next word attention trillion quadrillion again").split()
DISPLAY = {"red": "read", "Forty": "40-page", "page": None}

def card(id_, text, p, h, show, hide=None, r=(0, 0, 0), **kw):
    tr = {"p.show": [k(0, 0), k(show - 0.05, 0), k(show + 0.45, 1, 'linear')] + ([k(hide, 1), k(hide + 0.35, 0, 'linear')] if hide else [])}
    return {"id": id_, "type": "card", "text": text, "height": h, "p": p, "r": list(r), **CARD, **kw, "tracks": tr}

def d1():
    m = []   # objects inside the miniature (model units)
    m.append({"id": "d1base", "type": "mesh", "geo": {"type": "box", "args": [27, 0.6, 21]}, "p": [0, -0.3, -9], "receiveShadow": True, "castShadow": True, "mat": {"color": "#d8dcdf", "roughness": 0.7}})
    m.append({"id": "d1floor", "type": "mesh", "geo": {"type": "plane", "args": [26, 20]}, "r": [-90, 0, 0], "p": [0, 0.005, -9], "receiveShadow": True, "mat": {"map": "floorTiles", "roughness": 0.6, "color": "#e6eaee"}})
    for x in (-13.4, 13.4):
        m.append({"type": "mesh", "geo": {"type": "box", "args": [0.3, 3.2, 20]}, "p": [x, 1.6, -9], "castShadow": True, "receiveShadow": True, "mat": {"color": "#c9ced3", "roughness": 0.8}})
    m.append({"type": "mesh", "geo": {"type": "box", "args": [27, 3.2, 0.3]}, "p": [0, 1.6, -19.1], "castShadow": True, "receiveShadow": True, "mat": {"color": "#c9ced3", "roughness": 0.8}})
    for i, x in enumerate(ROWS_X):
        m.append({"id": f"racks{i}", "type": "inst", "p": [x, 0, -11], "seed": 100 + i, "castShadow": True, "receiveShadow": True,
                  "layout": {"grid": [1, 1, 20], "spacing": [1, 1, 0.64]}, "size": [1.05, 2.3, 0.6], "sizeJitter": [0, 0.03, 0],
                  "geo": {"type": "box", "args": [1, 1, 1]}, "palette": ["#3d4652", "#36404b", "#424c58"],
                  "mat": {"color": "#ffffff", "map": "rackFace", "emissiveMap": "rackLeds", "emissive": "#ffffff", "emissiveIntensity": 1.4, "roughness": 0.55, "metalness": 0.4}})
    for x in STREAMS_X:
        m.append({"type": "mesh", "geo": {"type": "box", "args": [0.46, 0.09, 14]}, "p": [x, 2.95, -11], "castShadow": True, "receiveShadow": True, "mat": {"color": "#e0a812", "roughness": 0.55}})
        for z in (-16, -11, -6):
            m.append({"type": "mesh", "geo": {"type": "box", "args": [0.06, 0.6, 0.06]}, "p": [x, 3.25, z], "mat": {"color": "#8a8f96", "metalness": 0.6, "roughness": 0.4}})
    for i, x in enumerate(STREAMS_X):
        m.append({"id": f"stream{i}", "type": "stream", "seed": 40 + i, "count": 46, "height": 0.2, "speed": V,
                  "points": [[x, 3.12, -18.5], [x, 3.12, -11], [x, 3.12, -3.5], [x, 3.4, -2.6], [x, 4.4, -2.2]],
                  "spread": [0.26, 0.05], "words": POOL[i:] + POOL[:i], "glow": 0.18,
                  "tracks": {"p.travel": [k(0, 0, 'linear'), k(at('N04', 'billion') - 0.4, V * (at('N04', 'billion') - 0.4), 'linear'),
                                          k(at('N04', 'second') + 0.6, V * (at('N04', 'billion') - 0.4) + 9 * V, 'in'), k(400, V * (at('N04', 'billion') - 0.4) + 9 * V + V * 3.5 * 300, 'linear')]}})
    # radio rows riding the stream, read as the radio speaks
    for line, x in [("A1", 3.2), ("A2", 6.4), ("A3", 9.6), ("A4", -3.2)]:
        ws = [{"w": DISPLAY.get(w.strip('.,'), w.strip('.,')), "at": t - 0.12} for w, t in OLD[line] if DISPLAY.get(w.strip('.,'), 1) is not None]
        m.append({"id": f"row{line}", "type": "tiles", "words": ws, "height": 0.34, "gap": 0.1, "enter": "rise", "dur": 0.4, "glow": 0.25,
                  "outAt": OLD[line + '_end'] + 1.4, "outDur": 0.5, "outDy": -0.4, "r": [0, 90, 0],
                  "tracks": {"p": [k(0, [x, 3.8, Z0], 'linear'), k(40, [x, 3.8, Z0 + V * 40], 'linear')]}})
    # 3.2 QUADRILLION: tiles leave every stream and assemble above the nave
    NZ = -9.0
    m.append({"id": "number", "type": "swarm", "count": 3600, "height": 0.1, "aspect": 1.7, "width": 15, "text": "3.2 QUADRILLION", "font": "800 300px Inter Display",
              "p": [0, 7.4, NZ], "from": {"box": [[-10, -4.3, -9], [10, -4.2, 6]], "hidden": True}, "stagger": 0.9, "lift": 1.2, "arc": 5,
              "words": POOL, "glow": 0.35, "seed": 77,
              "tracks": {"p.form": [k(0, 0), k(at('N01', 'three') - 0.35, 0), k(at('N01', 'tokens') + 0.2, 1, 'linear')],
                         "p.scatter": [k(0, 0), k(end('N04') + 0.3, 0), k(end('N04') + 1.6, 1, 'in')]}})
    # a token, explained: one long word breaks into its tokens on the bench, beside a short word that is one token
    TZ = 1.6
    t_tok = at('N02', 'token'); t_part = at('N02', 'part')
    m.append({"id": "longword", "type": "tiles", "p": [1.6, 0.5, TZ], "height": 1.0, "enter": "pop", "glow": 0.2, "words": [{"w": "understanding", "at": t_tok - 0.1}], "outAt": t_part - 0.1, "outDur": 0.25, "outDy": 0.0})
    m.append({"id": "pieces", "type": "tiles", "p": [1.6, 0.5, TZ], "height": 1.0, "gap": 0.35, "enter": "pop", "dur": 0.35, "glow": 0.25,
              "words": [{"w": "under", "at": t_part - 0.05}, {"w": "stand", "at": t_part + 0.05}, {"w": "ing", "at": t_part + 0.15}], "outAt": end('N04') + 0.3, "outDur": 0.4, "outDy": 1.5})
    m.append({"id": "shortword", "type": "tiles", "p": [-5.0, 0.5, TZ], "height": 1.0, "enter": "pop", "glow": 0.2, "words": [{"w": "the", "at": at('N02', 'short') - 0.1}], "outAt": end('N04') + 0.3, "outDur": 0.4, "outDy": 1.5})
    # comparison on the nave floor
    CZ = -7.0; U = 0.5
    t_m = at('N05', 'monthly'); t_grew = at('N05', 'grew'); t_300 = at('N05', 'three')
    cube = {"color": "#f2a740", "emissive": "#ff7a10", "emissiveIntensity": 0.06, "roughness": 0.25, "metalness": 0.0}
    m.append({"id": "cube_then", "type": "inst", "p": [-2.4, 0, CZ], "layout": {"grid": [1, 1, 1], "spacing": [U, U, U]}, "size": [U * .96] * 3, "geo": {"type": "roundbox", "args": [1, 1, 1, 0.05]},
              "castShadow": True, "mat": cube, "tracks": {"p.reveal": [k(0, 0), k(t_m - 0.2, 0), k(t_m + 0.3, 1, 'out')], "opacity": [k(0, 1), k(at('N06', 'take') - 0.2, 1), k(at('N06', 'take') + 0.3, 0)]}})
    m.append({"id": "tower", "type": "inst", "p": [1.8, 0, CZ], "layout": {"grid": [5, 12, 5], "spacing": [U, U, U]}, "size": [U * .96] * 3, "order": "y", "geo": {"type": "roundbox", "args": [1, 1, 1, 0.05]},
              "castShadow": True, "receiveShadow": True, "mat": cube,
              "tracks": {"p.reveal": [k(0, 0), k(t_grew, 0), k(at('N05', 'years') + 0.2, 1, 'inOut')], "p.soft": 0.03}})
    t_take = at('N06', 'take')
    m.append({"id": "books", "type": "inst", "p": [-2.4, 0, CZ], "seed": 5, "layout": {"grid": [20, 5, 6], "spacing": [0.075, 0.3, 0.25]}, "size": [0.068, 0.29, 0.24], "sizeJitter": [0.2, 0.05, 0.03],
              "order": "y", "castShadow": True, "receiveShadow": True, "palette": ["#7c3324", "#2e4c6c", "#3d5b40", "#8a6a2c", "#5b304c", "#c7b897", "#21385a", "#6b3d20", "#a23d2c", "#33302c"],
              "geo": {"type": "roundbox", "args": [1, 1, 1, 0.015]}, "mat": {"color": "#ffffff", "roughness": 0.7, "map": "bookSpine"},
              "tracks": {"p.reveal": [k(0, 0), k(at('N06', 'books') - 0.2, 0), k(at('N06', 'websites') + 0.3, 1, 'inOut')]}})
    t_tenth = at('N08', 'tenth'); t_let = start('N09'); t_ten = at('N10', 'ten')
    m.append({"id": "tenth", "type": "mesh", "geo": {"type": "box", "args": [2.6, 0.6, 2.6]}, "p": [1.8, 0.3, CZ], "mat": {"type": "basic", "color": "#fff3dc", "transparent": True, "opacity": 0.55, "depthWrite": False},
              "tracks": {"opacity": [k(0, 0), k(t_tenth - 0.1, 0), k(t_tenth + 0.3, 1, 'out'), k(t_let + 0.2, 1), k(t_let + 0.6, 0)]}})
    for b in range(10):
        m.append({"id": f"band{b}", "type": "mesh", "geo": {"type": "box", "args": [2.62, 0.6, 2.62]}, "p": [1.8, 0.3 + b * 0.6, CZ], "mat": {"type": "basic", "color": "#fff1d6", "transparent": True, "opacity": 0.5, "depthWrite": False},
                  "tracks": {"opacity": [k(0, 0), k(t_ten - 0.25 + b * 0.11, 0), k(t_ten - 0.1 + b * 0.11, 1, 'out'), k(t_ten + 0.35 + b * 0.11, 0.0, 'in')]}})
    t_same = at('N10', 'same')
    m.append({"id": "loop", "type": "stream", "closed": True, "count": 120, "height": 0.16, "speed": 3.2, "seed": 9, "glow": 0.3,
              "points": [[-2.4, 1.6, CZ - 0.2], [-1.7, 4.8, CZ - 2.0], [1.8, 7.6, CZ - 1.4], [4.5, 6.0, CZ - 0.2], [4.1, 2.6, CZ + 1.4], [1.8, 0.5, CZ + 2.3], [-1.1, 0.5, CZ + 1.6]],
              "spread": [0.25, 0.25], "words": ["the", "same", "words", "passing", "through", "again", "and", "again"],
              "tracks": {"p.opacity": [k(0, 0), k(t_same - 0.3, 0), k(t_same + 0.4, 1), k(end('N11') + 1, 1), k(end('N11') + 1.6, 0)],
                         "p.density": [k(0, 0.2), k(t_same, 0.3), k(at('N10', 'again', 2), 1)]}})
    objs = [{"id": "d1", "type": "group", "p": F.p, "s": F.s, "children": m}]

    # camera keys (world). Radio rows: tracking shots alongside the trays, whips in the tuning gaps
    def row_cam(x, t): return F.w([x + 4.4, 4.9, Z0 + V * t + 1.2])
    def row_tgt(x, t): return F.w([x, 3.7, Z0 + V * t - 0.2])
    xs = [3.2, 6.4, 9.6, -3.2]; whips = [(3.12, 3.78), (6.33, 6.98), (8.23, 8.88)]
    pos = [k(0, row_cam(xs[0], 0), 'linear')]; tgt = [k(0, row_tgt(xs[0], 0), 'linear')]; blur = [k(0, 0)]
    for j, (a, b) in enumerate(whips):
        pos += [k(a, row_cam(xs[j], a), 'linear'), k(b, row_cam(xs[j + 1], b), 'inOutQuint')]
        tgt += [k(a, row_tgt(xs[j], a), 'linear'), k(b, row_tgt(xs[j + 1], b), 'inOutQuint')]
        blur += [k(a, 0), k((a + b) / 2, 0.035, 'in'), k(b, 0, 'out')]
    tc = 10.4
    pos += [k(tc, row_cam(xs[3], tc), 'linear'), k(12.1, F.w([0, 13, 16]), 'inOutQuint'), k(end('N01') + 0.2, F.w([0, 11.5, 13]), 'inOutSine'),
            k(start('N02') + 0.2, F.w([-1.5, 5.5, 13.5]), 'inOutSine'), k(end('N02'), F.w([-1.2, 5.2, 12.8]), 'linear'),
            k(start('N03') + 0.3, F.w([0, 11.5, 14]), 'inOutSine'), k(end('N04') + 0.2, F.w([0, 10.5, 12]), 'inOutSine'),
            k(at('N05', 'monthly') - 0.2, F.w([-2.5, 7.5, 9.5]), 'inOutQuint'), k(at('N06', 'take') - 0.2, F.w([-3.2, 7.0, 9.8]), 'inOutSine'),
            k(at('N08', 'tenth') - 0.3, F.w([-1.0, 6.4, 8.8]), 'inOutSine'), k(start('N10') - 0.1, F.w([-2.6, 7.8, 9.6]), 'inOutSine'),
            k(end('N10'), F.w([-1.0, 9.5, 10.5]), 'inOutSine')]
    tgt += [k(tc, row_tgt(xs[3], tc), 'linear'), k(12.1, F.w([0, 5.8, -9]), 'inOutQuint'), k(end('N01') + 0.2, F.w([0, 5.6, -9]), 'inOutSine'),
            k(start('N02') + 0.2, F.w([-1.2, 0.8, 1.6]), 'inOutSine'), k(end('N02'), F.w([-1.2, 0.8, 1.6]), 'linear'),
            k(start('N03') + 0.3, F.w([0, 5.2, -9]), 'inOutSine'), k(end('N04') + 0.2, F.w([0, 5.0, -9]), 'inOutSine'),
            k(at('N05', 'monthly') - 0.2, F.w([0, 2.4, CZ]), 'inOutQuint'), k(at('N06', 'take') - 0.2, F.w([-0.6, 2.2, CZ]), 'inOutSine'),
            k(at('N08', 'tenth') - 0.3, F.w([0.4, 1.8, CZ]), 'inOutSine'), k(start('N10') - 0.1, F.w([0, 2.6, CZ]), 'inOutSine'),
            k(end('N10'), F.w([0.4, 3.4, CZ]), 'inOutSine')]
    C = lambda *a, **kw: objs.append(pcard(a[0], a[1], pos, tgt, *a[2:], **kw))
    C("c_tokens", "tokens processed every month", at('N01', 'tokens'), end('N01') + 0.25, sy=-0.5, d=0.45)
    C("c_token", "token = a short word,\nor part of a longer one", at('N02', 'small'), end('N02') + 0.3, sx=0.0, sy=0.42, d=0.32, rel=0.04)
    C("c_google", "Google alone · by its own count", at('N03', 'Google'), end('N03') + 0.2, sy=-0.5, d=0.45)
    C("c_second", "more than 1,000,000,000 tokens every second", at('N04', 'billion') - 0.1, end('N04') + 0.4, sy=-0.5, d=0.45, rel=0.04, ink="#8a3f06")
    C("c_then", "one month,\ntwo years ago", t_m, t_take - 0.1, sx=-0.45, sy=-0.38, d=0.3, rel=0.04)
    C("c_300", "×300 in two years", t_300 - 0.05, t_take - 0.1, sx=0.42, sy=0.32, d=0.3, ink="#8a3f06")
    C("c_human", "all usable public text:\nbooks · articles · websites", at('N06', 'usable'), t_let, sx=-0.38, sy=0.36, d=0.3, rel=0.038)
    C("c_300T", "≈ 300 trillion tokens", at('N07', 'three') - 0.1, t_let, sx=-0.42, sy=-0.42, d=0.3, ink="#8a3f06")
    C("c_tenth", "≈ 1/10 of one month", t_tenth - 0.1, t_let + 0.4, sx=0.42, sy=-0.42, d=0.3)
    C("c_x10", "×10, every month", t_ten - 0.05, end('N10') + 0.3, sx=-0.42, sy=0.36, d=0.3, ink="#8a3f06")
    return objs, pos, tgt, blur
