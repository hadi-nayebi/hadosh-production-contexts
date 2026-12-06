"""Unit 1 - SCALE. Place: a hyperscale data-centre hall at night. Racks line a central nave; yellow fibre trays
run above every aisle and carry the token stream (amber tiles bearing words). Why this place: tokens are produced and
processed here; the hall's repetition gives scale a physical body. Hand-over: the camera rises with the stream into the
ceiling outlet and comes out over the city (Unit 2)."""
from common import at, end, k, W

ROWS_X = [-17.6, -14.4, -11.2, -8.0, -4.8, 4.8, 8.0, 11.2, 14.4, 17.6]
STREAMS_X = [-16.0, -12.8, -9.6, -6.4, -3.2, 3.2, 6.4, 9.6, 12.8, 16.0]
V = 1.6                      # stream speed, m/s
Z0 = -40.0                   # where the tracked agent rows start at t=0
POOL = ("every month Google tokens words search answer voice text document summary language translate contract notice "
        "Spanish bids compared read before scale public written estimate processed work speech billions millions human "
        "the of a to is and in that it for model next word attention trillion quadrillion again").split()

DISPLAY = {"red": "read", "Forty": "40-page", "page": None}  # on-screen spelling; the voice script respells for the TTS

def u1():
    T0, T1 = 0.0, 46.85
    objs = []
    # ---- set: floor, ceiling, walls
    objs.append({"id": "floor", "type": "mesh", "geo": {"type": "plane", "args": [140, 140]}, "r": [-90, 0, 0], "p": [0, 0, -20], "receiveShadow": True,
                 "mat": {"color": "#c9d2dc", "map": "floorTiles", "roughness": 0.32, "metalness": 0.35, "envMapIntensity": 0.6}})
    objs.append({"id": "ceiling", "type": "mesh", "geo": {"type": "plane", "args": [140, 140]}, "r": [90, 0, 0], "p": [0, 14.0, -20], "mat": {"color": "#1a222d", "roughness": 0.8}})
    objs.append({"id": "backwall", "type": "mesh", "geo": {"type": "plane", "args": [60, 16]}, "p": [0, 7, -52], "mat": {"color": "#1a2330", "roughness": 0.8}})
    # ---- racks: 10 rows x 70 cabinets, fronts face the aisles; LEDs are an emissive map
    for i, x in enumerate(ROWS_X):
        objs.append({"id": f"racks{i}", "type": "inst", "p": [x, 0, -26], "seed": 100 + i, "castShadow": True, "receiveShadow": True,
                     "layout": {"grid": [1, 1, 64], "spacing": [1, 1, 0.64]}, "size": [1.05, 2.3, 0.6], "sizeJitter": [0, 0.04, 0],
                     "geo": {"type": "box", "args": [1, 1, 1]}, "palette": ["#2a313b", "#232a33", "#30363f", "#1e242c"],
                     "mat": {"color": "#ffffff", "map": "rackFace", "emissiveMap": "rackLeds", "emissive": "#ffffff", "emissiveIntensity": 2.2, "roughness": 0.55, "metalness": 0.5}})
    # ---- fibre trays (yellow, as real data-centre fibre runways) and ceiling light strips
    objs.append({"id": "trays", "type": "inst", "p": [0, 2.95, -24], "layout": {"grid": [10, 1, 1], "spacing": [3.2, 1, 1], "skip": [[4, 5, 0, 0]]},
                 "size": [0.46, 0.09, 52], "geo": {"type": "box", "args": [1, 1, 1]}, "receiveShadow": True,
                 "mat": {"color": "#d8a106", "roughness": 0.55, "metalness": 0.1}})
    for x in (-3.2, 3.2):
        objs.append({"id": f"navetray{x}", "type": "mesh", "geo": {"type": "box", "args": [0.46, 0.09, 52]}, "p": [x, 2.95, -24], "mat": {"color": "#d8a106", "roughness": 0.55}})
    objs.append({"id": "lightstrips", "type": "inst", "p": [0, 13.8, -24], "layout": {"grid": [12, 1, 1], "spacing": [3.2, 1, 1]},
                 "size": [0.25, 0.06, 50], "geo": {"type": "box", "args": [1, 1, 1]}, "mat": {"type": "basic", "color": "#ffffff"}})
    # ---- the token stream on every tray; it rises into the ceiling outlets at the hall front (z ~ 2)
    for i, x in enumerate(STREAMS_X):
        objs.append({"id": f"stream{i}", "type": "stream", "seed": 40 + i, "count": 130, "height": 0.2, "speed": V,
                     "points": [[x, 3.12, -51], [x, 3.12, -20], [x, 3.12, 0], [x, 5.0, 2.6], [x, 14.2, 3.4]],
                     "spread": [0.28, 0.06], "words": POOL[i:] + POOL[:i], "glow": 0.6})
    # dust motes in the cold light (ambient layer)
    objs.append({"id": "dust", "type": "points", "count": 1400, "box": [[-6, 0.3, -30], [6, 12, 6]], "size": 1.6, "color": "#cfe2ff", "opacity": 0.35, "drift": 0.25, "seed": 3})

    # ---- radio voices as rows riding the stream (tracking shot); each row's words rise as they are spoken
    agent = [("A1", 3.2), ("A2", 6.4), ("A3", 9.6), ("A4", 12.8)]
    for line, x in agent:
        ws = [{"w": DISPLAY.get(w.strip('.,'), w.strip('.,')), "at": t - 0.12} for w, t in W[line] if DISPLAY.get(w.strip('.,'), 1) is not None]
        objs.append({"id": f"row{line}", "type": "tiles", "words": ws, "height": 0.3, "gap": 0.12, "enter": "rise", "dur": 0.45, "glow": 0.9,
                     "outAt": end(line) + 1.6, "outDur": 0.6, "outDy": -0.4, "r": [0, 90, 0],
                     "tracks": {"p": [k(0, [x, 3.78, Z0], 'linear'), k(46, [x, 3.78, Z0 + V * 46], 'linear')]}})

    # ---- 3.2 QUADRILLION: tiles leave every stream and assemble the number over the nave
    NUM_Z = -15.0
    objs.append({"id": "number", "type": "swarm", "count": 4600, "height": 0.092, "aspect": 1.7, "width": 17,
                 "text": "3.2 QUADRILLION", "font": "800 300px Inter Display", "p": [0, 8.6, NUM_Z],
                 "from": {"box": [[-16, -5.5, -36], [16, -5.4, 14]], "hidden": True}, "stagger": 0.9, "lift": 1.5, "arc": 6,
                 "words": POOL, "glow": 0.5, "seed": 77,
                 "tracks": {"p.form": [k(0, 0), k(at('L01', 'three') - 0.35, 0), k(at('L01', 'tokens') + 0.2, 1, 'linear')],
                            "p.scatter": [k(0, 0), k(end('L02') + 0.45, 0), k(end('L02') + 1.9, 1, 'in')]}})
    objs.append({"id": "lab_tokens", "type": "label", "text": "tokens processed every month", "height": 1.0, "weight": 600, "color": "#f4e9d6", "bg": "rgba(6,10,16,0.62)", "pad": 0.3,
                 "p": [0, 6.25, NUM_Z],
                 "tracks": {"p.reveal": [k(0, 0), k(at('L01', 'tokens'), 0), k(at('L01', 'month') + 0.2, 1, 'linear')],
                            "p.opacity": [k(0, 1), k(end('L02') + 0.05, 1), k(end('L02') + 0.4, 0)]}})
    objs.append({"id": "lab_google", "type": "label", "text": "Google alone · by Google's own count", "height": 0.8, "weight": 500, "color": "#ffbf73", "bg": "rgba(6,10,16,0.62)", "pad": 0.3,
                 "p": [0, 4.9, NUM_Z],
                 "tracks": {"p.reveal": [k(0, 0), k(at('L02', 'Google'), 0), k(end('L02'), 1, 'linear')],
                            "p.opacity": [k(0, 1), k(end('L02') + 0.05, 1), k(end('L02') + 0.4, 0)]}})

    # ---- comparison on the nave floor: one month two years ago (1 cube) vs now (300 cubes)
    CZ = -15.0; U = 0.5
    t_month = at('L03', 'monthly'); t_grew = at('L03', 'grew'); t_300 = at('L03', 'three')
    objs.append({"id": "cube_then", "type": "inst", "p": [-1.7, 0, CZ], "layout": {"grid": [1, 1, 1], "spacing": [U, U, U]}, "size": [U * .96] * 3,
                 "geo": {"type": "roundbox", "args": [1, 1, 1, 0.04]}, "castShadow": True,
                 "mat": {"color": "#ffb24d", "emissive": "#ff6a00", "emissiveIntensity": 0.14, "roughness": 0.28, "metalness": 0.15},
                 "tracks": {"p.reveal": [k(0, 0), k(t_month, 0), k(t_month + 0.5, 1, 'out')], "opacity": [k(0, 1), k(at('L04', 'all') - 0.2, 1), k(at('L04', 'all') + 0.4, 0)]}})
    objs.append({"id": "tower", "type": "inst", "p": [1.9, 0, CZ], "layout": {"grid": [5, 12, 5], "spacing": [U, U, U]}, "size": [U * .96] * 3, "order": "y",
                 "geo": {"type": "roundbox", "args": [1, 1, 1, 0.04]}, "castShadow": True, "receiveShadow": True,
                 "mat": {"color": "#ffb24d", "emissive": "#ff6a00", "emissiveIntensity": 0.14, "roughness": 0.28, "metalness": 0.15},
                 "tracks": {"p.reveal": [k(0, 0), k(t_grew, 0), k(at('L03', 'years') + 0.3, 1, 'inOut')], "p.soft": 0.03}})
    objs.append({"id": "lab_then", "type": "label", "bg": "rgba(6,10,16,0.5)", "text": "one month,\ntwo years ago", "height": 0.42, "weight": 600, "color": "#f4e9d6", "p": [-1.7, 1.55, CZ + 0.4],
                 "tracks": {"p.reveal": [k(0, 0), k(t_month, 0), k(t_month + 0.8, 1, 'linear')], "opacity": [k(0, 1), k(at('L04', 'all') - 0.2, 1), k(at('L04', 'all') + 0.4, 0)]}})
    objs.append({"id": "x300", "type": "text3d", "text": "×300", "font": "display", "size": 0.9, "depth": 0.22, "p": [4.4, 3.9, CZ + 1.2], "castShadow": True,
                 "mat": {"color": "#ffd59a", "emissive": "#ff8a20", "emissiveIntensity": 0.22, "roughness": 0.3, "metalness": 0.2},
                 "tracks": {"p.reveal": [k(0, 0), k(t_300 - 0.1, 0), k(t_300 + 0.7, 1, 'linear')], "opacity": [k(0, 1), k(at('L04', 'all') - 0.2, 1), k(at('L04', 'all') + 0.4, 0)]}})
    objs.append({"id": "lab_2y", "type": "label", "bg": "rgba(6,10,16,0.5)", "text": "in two years", "height": 0.5, "weight": 600, "color": "#f4e9d6", "p": [4.4, 3.25, CZ + 1.2],
                 "tracks": {"p.reveal": [k(0, 0), k(at('L03', 'two') - 0.05, 0), k(at('L03', 'years') + 0.3, 1, 'linear')], "opacity": [k(0, 1), k(at('L04', 'all') - 0.2, 1), k(at('L04', 'all') + 0.4, 0)]}})

    # ---- all usable public human text: a block of books ~ 1/10 of the monthly tower (27 of 300 cubes)
    t_all = at('L04', 'all'); t_300T = at('L04', 'three')
    objs.append({"id": "books", "type": "inst", "p": [-1.7, 0, CZ], "seed": 5, "layout": {"grid": [20, 5, 6], "spacing": [0.075, 0.3, 0.25]},
                 "size": [0.068, 0.29, 0.24], "sizeJitter": [0.2, 0.05, 0.03], "order": "y", "castShadow": True, "receiveShadow": True,
                 "palette": ["#6e2a20", "#2b4462", "#37523a", "#7c5f28", "#4f2a42", "#b9ab90", "#1d3149", "#5f361d", "#8f3426", "#2a2a2a"],
                 "geo": {"type": "roundbox", "args": [1, 1, 1, 0.015]}, "mat": {"color": "#ffffff", "roughness": 0.7, "map": "bookSpine"},
                 "tracks": {"p.reveal": [k(0, 0), k(t_all, 0), k(at('L04', 'written') + 0.3, 1, 'inOut')]}})
    objs.append({"id": "lab_human", "type": "label", "bg": "rgba(6,10,16,0.5)", "text": "all usable public\nhuman text\n≈ 300 trillion tokens", "height": 0.4, "weight": 600,
                 "colors": ["#f4e9d6", "#f4e9d6", "#ffbf73"], "p": [-1.7, 2.75, CZ + 0.6],
                 "tracks": {"p.reveal": [k(0, 0), k(at('L04', 'usable'), 0), k(at('L04', 'tokens') + 0.4, 1, 'linear')], "opacity": [k(0, 1), k(at('L06', 'Let') - 0.1, 1), k(at('L06', 'Let') + 0.5, 0)]}})
    # a tenth: the bottom 30 cubes of the tower light up white, the books slide beside them
    t_tenth = at('L05', 'tenth')
    objs[[o["id"] for o in objs].index("tower")]["tracks"]["emissive"] = [k(0, 0.45), k(t_tenth - 0.2, 0.45), k(t_tenth + 0.4, 0.2), k(at('L06', 'Let'), 0.2), k(at('L06', 'again') + 0.4, 0.45)]
    objs.append({"id": "tenth", "type": "mesh", "geo": {"type": "box", "args": [2.6, 0.6, 2.6]}, "p": [1.9, 0.3, CZ],
                 "mat": {"type": "basic", "color": "#fff3dc", "transparent": True, "opacity": 0.55, "depthWrite": False},
                 "tracks": {"opacity": [k(0, 0), k(t_tenth - 0.1, 0), k(t_tenth + 0.35, 1, 'out'), k(at('L06', 'Let'), 1), k(at('L06', 'Let') + 0.5, 0)]}})
    objs.append({"id": "lab_tenth", "type": "label", "bg": "rgba(6,10,16,0.5)", "text": "≈ 1/10 of one month", "height": 0.46, "weight": 600, "color": "#fff3dc", "p": [3.1, 0.75, CZ + 1.5], "anchor": "left",
                 "tracks": {"p.reveal": [k(0, 0), k(t_tenth - 0.1, 0), k(at('L05', 'volume'), 1, 'linear')], "opacity": [k(0, 1), k(at('L06', 'Let'), 1), k(at('L06', 'Let') + 0.5, 0)]}})
    # ten times: the tower is cut into ten bands that light in sequence
    t_ten = at('L07', 'ten'); bands = []
    for b in range(10):
        bands.append({"id": f"band{b}", "type": "mesh", "geo": {"type": "box", "args": [2.62, 0.6, 2.62]}, "p": [1.9, 0.3 + b * 0.6, CZ],
                      "mat": {"type": "basic", "color": "#fff1d6", "transparent": True, "opacity": 0.5, "depthWrite": False},
                      "tracks": {"opacity": [k(0, 0), k(t_ten - 0.25 + b * 0.11, 0), k(t_ten - 0.1 + b * 0.11, 1, 'out'), k(t_ten + 0.35 + b * 0.11, 0.0, 'in')]}})
    objs += bands
    objs.append({"id": "x10", "type": "text3d", "text": "×10", "font": "display", "size": 0.9, "depth": 0.22, "p": [-1.7, 3.65, CZ + 0.6], "castShadow": True,
                 "mat": {"color": "#ffd59a", "emissive": "#ff8a20", "emissiveIntensity": 0.22, "roughness": 0.3, "metalness": 0.2},
                 "tracks": {"p.reveal": [k(0, 0), k(t_ten - 0.05, 0), k(t_ten + 0.6, 1, 'linear')], "opacity": [k(0, 1), k(at('L07', 'same') - 0.6, 1), k(at('L07', 'same'), 0)]}})
    objs.append({"id": "lab_estimate", "type": "label", "bg": "rgba(6,10,16,0.5)", "text": "the whole estimate,\nevery month", "height": 0.42, "weight": 600, "color": "#f4e9d6", "p": [-1.7, 2.45, CZ + 0.6],
                 "tracks": {"p.reveal": [k(0, 0), k(at('L07', 'that'), 0), k(at('L07', 'estimate') + 0.4, 1, 'linear')], "opacity": [k(0, 1), k(at('L07', 'same') - 0.6, 1), k(at('L07', 'same'), 0)]}})
    # the same words, again and again: a closed loop of tiles from the books through the tower and back
    objs.append({"id": "loop", "type": "stream", "closed": True, "count": 150, "height": 0.16, "speed": 3.2, "seed": 9,
                 "points": [[-1.7, 1.6, CZ - 0.2], [-1.0, 4.8, CZ - 2.0], [1.9, 7.6, CZ - 1.4], [4.6, 6.0, CZ - 0.2], [4.2, 2.6, CZ + 1.4], [1.9, 0.5, CZ + 2.3], [-1.0, 0.5, CZ + 1.6]],
                 "spread": [0.25, 0.25], "words": ["the", "same", "words", "passing", "through", "again", "and", "again"], "glow": 1.4,
                 "tracks": {"p.opacity": [k(0, 0), k(at('L07', 'same') - 0.3, 0), k(at('L07', 'same') + 0.4, 1), k(T1, 1)],
                            "p.density": [k(0, 0.2), k(at('L07', 'same'), 0.3), k(at('L07', 'again', 2), 1)]}})

    # ---- camera: tracking rows (each whip in a tuning gap), crane up the nave, then the floor comparison
    def row_cam(x, t): return [x + 5.0, 4.3, Z0 + V * t + 0.7]
    def row_tgt(x, t): return [x, 3.6, Z0 + V * t - 0.1]
    whips = [(3.12, 3.78), (6.33, 6.98), (8.23, 8.88)]
    pos = [k(0.0, row_cam(3.2, 0.0), 'linear')]; tgt = [k(0.0, row_tgt(3.2, 0.0), 'linear')]; blur = [k(0, 0)]
    xs = [3.2, 6.4, 9.6, 12.8]
    for j, (a, b) in enumerate(whips):
        pos += [k(a, row_cam(xs[j], a), 'linear'), k(b, row_cam(xs[j + 1], b), 'inOutQuint')]
        tgt += [k(a, row_tgt(xs[j], a), 'linear'), k(b, row_tgt(xs[j + 1], b), 'inOutQuint')]
        blur += [k(a, 0), k((a + b) / 2, 0.045, 'in'), k(b, 0, 'out')]
    tc = 10.45
    pos += [k(tc, row_cam(12.8, tc), 'linear'), k(12.2, [2.0, 9.0, 4.5], 'inOutQuint'), k(end('L02') + 0.4, [0.0, 8.0, 1.6], 'inOutSine'),
            k(at('L03', 'monthly') - 0.1, [-1.7, 5.3, -4.4], 'inOutQuint'), k(at('L04', 'all') - 0.3, [-2.2, 5.0, -5.2], 'inOutSine'),
            k(at('L05', 'tenth') - 0.2, [-1.2, 4.6, -5.4], 'inOutSine'), k(at('L07', 'Every') - 0.1, [-2.0, 5.2, -4.6], 'inOutSine'),
            k(end('L07') - 0.2, [-1.0, 5.6, -5.6], 'inOutSine'), k(T1, [0.5, 7.8, -13.0], 'inExpo')]
    tgt += [k(tc, row_tgt(12.8, tc), 'linear'), k(12.2, [0.0, 7.2, NUM_Z], 'inOutQuint'), k(end('L02') + 0.4, [0.0, 7.0, NUM_Z], 'inOutSine'),
            k(at('L03', 'monthly') - 0.1, [0.3, 3.0, CZ], 'inOutQuint'), k(at('L04', 'all') - 0.3, [0.0, 2.7, CZ], 'inOutSine'),
            k(at('L05', 'tenth') - 0.2, [0.6, 2.4, CZ], 'inOutSine'), k(at('L07', 'Every') - 0.1, [0.2, 3.0, CZ], 'inOutSine'),
            k(end('L07') - 0.2, [0.6, 3.8, CZ], 'inOutSine'), k(T1, [0.4, 7.0, CZ - 0.6], 'inExpo')]
    cam = {"fov": [k(0, 38), k(10.45, 38), k(12.2, 42), k(end('L02'), 40), k(at('L03', 'monthly'), 42), k(T1, 30, 'inExpo')],
           "position": pos, "target": tgt, "near": 0.05, "far": 300, "shake": {"amp": [k(0, 0.012), k(12, 0.006)], "freq": 0.35}}
    return {
        "id": "u1-scale", "start": T0, "end": T1 + 0.0,
        "scene": {"background": "#0c1520", "fog": {"color": "#0e1824", "density": [k(0, 0.04), k(12, 0.026), k(20, 0.03)]}, "envIntensity": 0.6, "exposure": [k(0, 0.0), k(0.7, 1.05, 'out'), k(T1, 1.1)]},
        "post": {"bloom": [k(0, 0.65), k(T1 - 1.2, 0.65), k(T1, 1.1, 'in')], "bloomRadius": 0.5, "bloomThreshold": 0.78, "vignette": 0.42, "grain": 0.03, "blur": blur, "blurDir": [1, 0],
                 "gain": [1.0, 1.0, 1.02]},
        "camera": cam,
        "lights": [{"type": "hemi", "color": "#9cc0ff", "ground": "#141a22", "intensity": 1.3},
                   {"type": "dir", "color": "#d6e6ff", "intensity": 1.1, "p": [6, 22, 8], "target": [0, 0, -16], "castShadow": True, "shadow": {"area": 22, "size": 2048, "far": 80}},
                   {"type": "point", "color": "#ffa24a", "intensity": 18, "distance": 14, "decay": 2, "p": [0, 7.5, NUM_Z + 2]},
                   {"type": "point", "color": "#ffb060", "intensity": 0, "distance": 12, "p": [0, 4.5, CZ + 3.5], "tracks": {"intensity": [k(0, 0), k(20, 0), k(21.5, 8), k(T1, 8)]}}],
        "objects": objs,
    }
