"""Unit 2 - WORK. Place: a city at night (towers with lit windows over a lit street grid), then the night side of the
Earth. Why: tokens leave the hall and go to work where people are; the electricity comparison needs a real grid
(pylons and cables at the city edge); 'humanity ... at this scale' needs the planet. Hand-over in: the stream rises out of
the hall's ceiling outlet and comes down over the city. Hand-over out: the camera falls toward one city's lights,
which become the desk lamp of Unit 3."""
import math
from common import at, end, k, W

POOL = ("answer search voice text summary document translate speech words written language work token Spanish notice "
        "question reply meeting report email code letter message note invoice schedule lesson recipe map route").split()

def latlon(lat, lon, R):
    phi = (lon + 180) / 360 * 2 * math.pi; th = (90 - lat) / 180 * math.pi
    return [round(-R * math.cos(phi) * math.sin(th), 3), round(R * math.cos(th), 3), round(R * math.sin(phi) * math.sin(th), 3)]

def u2a():
    T0, T1 = 46.85, 77.9
    objs = []
    # sky dome and stars
    objs.append({"id": "sky", "type": "mesh", "geo": {"type": "sphere", "args": [900, 48, 24]}, "mat": {"type": "basic", "map": "nightSky", "side": "back", "fog": False}})
    objs.append({"id": "stars", "type": "points", "count": 2500, "shell": 800, "size": 1.6, "color": "#dfe8ff", "opacity": 0.8, "seed": 12})
    # ground with the lit street grid (each 9 m cell = one block plus its street)
    objs.append({"id": "ground", "type": "mesh", "geo": {"type": "plane", "args": [198, 198]}, "r": [-90, 0, 0], "receiveShadow": True,
                 "mat": {"color": "#1a1c22", "roughness": 0.85, "emissiveMap": "streets", "emissive": "#ffffff", "emissiveIntensity": 1.0}})
    objs.append({"id": "outskirts", "type": "mesh", "geo": {"type": "plane", "args": [1600, 1600]}, "r": [-90, 0, 0], "p": [0, -0.05, 0],
                 "mat": {"color": "#0c0e12", "roughness": 0.95, "emissiveMap": "streetsFar", "emissive": "#ffffff", "emissiveIntensity": 0.7}})
    # towers: 22 x 22 blocks, the central four kept for the hero tower
    objs.append({"id": "towers", "type": "inst", "seed": 7, "castShadow": True, "receiveShadow": True,
                 "layout": {"grid": [22, 1, 22], "spacing": [9, 1, 9], "skip": [[10, 11, 10, 11], [8, 13, 12, 15]], "keep": 0.93},
                 "size": [6.2, 26, 6.2], "sizeJitter": [0.25, 0.85, 0.25], "geo": {"type": "box", "args": [1, 1, 1]},
                 "palette": ["#3a4250", "#2e3440", "#454c58", "#353b46"],
                 "mat": {"color": "#ffffff", "map": "facade", "emissiveMap": "windows", "emissive": "#ffffff", "emissiveIntensity": 1.6, "roughness": 0.6, "metalness": 0.3},
                 "tracks": {"emissive": [k(0, 1.6), k(at('L11', 'Millions') - 0.2, 1.6), k(at('L11', 'speech'), 2.6), k(end('L12'), 2.6), k(at('L13', 'Words'), 1.6)]}})
    # hero tower whose windows we look into
    objs.append({"id": "hero", "type": "mesh", "geo": {"type": "box", "args": [15, 44, 10]}, "p": [0, 22, 0], "castShadow": True, "receiveShadow": True,
                 "mat": {"color": "#2a3039", "map": "facade", "emissiveMap": "windows", "emissive": "#ffffff", "emissiveIntensity": 1.2, "roughness": 0.5, "metalness": 0.4}})
    # three office windows on its front face: each a frame, a dark room and a screen doing one job
    SY, SZ = 22.0, 5.06
    for x in (-4.6, 0.0, 4.6):
        objs.append({"id": f"room{x}", "type": "mesh", "geo": {"type": "box", "args": [3.9, 2.9, 0.1]}, "p": [x, SY, SZ - 0.02], "mat": {"color": "#0d1118", "roughness": 0.9}})
        objs.append({"id": f"frame{x}", "type": "mesh", "geo": {"type": "box", "args": [4.1, 0.14, 0.25]}, "p": [x, SY - 1.48, SZ + 0.05], "mat": {"color": "#8b939e", "metalness": 0.8, "roughness": 0.35}})
        objs.append({"id": f"frameT{x}", "type": "mesh", "geo": {"type": "box", "args": [4.1, 0.14, 0.25]}, "p": [x, SY + 1.48, SZ + 0.05], "mat": {"color": "#8b939e", "metalness": 0.8, "roughness": 0.35}})
    F = "Inter"
    t_s = at('L09', 'search'); t_ans = at('L09', 'written')
    objs.append({"id": "scr_search", "type": "screen", "p": [-4.6, SY, SZ + 0.1], "size": [3.6, 2.25], "w": 1152, "h": 720, "bg": "#f4f1ea", "radius": 18,
                 "ops": [{"op": "rect", "x": 70, "y": 70, "w": 1012, "h": 110, "r": 55, "fill": "#ffffff", "stroke": "#c9c3b6", "lw": 4},
                         {"op": "circle", "x": 130, "y": 125, "r": 22, "stroke": "#7a7366", "lw": 6},
                         {"op": "text", "text": "how far away is the moon?", "x": 180, "y": 146, "font": f"500 58px {F}", "fill": "#1c1a16", "at": t_s - 0.3, "type": 24},
                         {"op": "para", "text": "About 384,400 km on average, roughly thirty Earths lined up side by side.", "x": 80, "y": 290, "w": 990, "lh": 84,
                          "font": f"600 64px {F}", "fill": "#1c1a16", "at": t_ans - 0.1, "type": 46}]})
    t_v = at('L10', 'voice'); t_doc = at('L10', 'long'); t_sum = at('L10', 'summary')
    objs.append({"id": "scr_voice", "type": "screen", "p": [0.0, SY, SZ + 0.1], "size": [3.6, 2.25], "w": 1152, "h": 720, "bg": "#f4f1ea", "radius": 18,
                 "ops": [{"op": "bars", "x": 90, "y": 220, "n": 60, "step": 16.5, "bw": 9, "min": 16, "max": 170, "fill": "#d0661a", "seed": 4, "at": t_v - 0.4},
                         {"op": "para", "text": "“Meet me at the station at six.”", "x": 80, "y": 470, "w": 990, "lh": 84, "font": f"600 64px {F}", "fill": "#1c1a16", "at": at('L10', 'text') - 0.1, "type": 40}]})
    doc_lines = [{"op": "rect", "x": 80, "y": 70 + i * 34, "w": 990 - (i * 137 % 260), "h": 14, "fill": "#b9b2a4", "at": t_doc - 0.3, "until": t_sum + 0.2} for i in range(18)]
    objs.append({"id": "scr_doc", "type": "screen", "p": [4.6, SY, SZ + 0.1], "size": [3.6, 2.25], "w": 1152, "h": 720, "bg": "#f4f1ea", "radius": 18,
                 "ops": doc_lines + [{"op": "text", "text": "Summary", "x": 80, "y": 140, "font": f"700 64px {F}", "fill": "#b5520f", "at": t_sum + 0.2},
                                     {"op": "para", "text": "Rent rises 4% in May. Repairs are paid by the owner.", "x": 80, "y": 260, "w": 990, "lh": 84, "font": f"600 64px {F}", "fill": "#1c1a16", "at": t_sum + 0.35, "type": 60}]})
    # streams: tokens arrive from the sky (from the hall) and dive into windows all over the city
    import random
    R = random.Random(5); streams = []
    for i in range(16):
        tx, tz = R.uniform(-80, 80), R.uniform(-80, 80); ty = R.uniform(8, 40)
        streams.append({"id": f"cs{i}", "type": "stream", "seed": 60 + i, "count": 90, "height": 0.9, "speed": 14, "glow": 1.4,
                        "points": [[tx * 0.2 + R.uniform(-30, 30), 140, -260], [tx * 0.5, 90, -120 + tz * 0.3], [tx, ty + 25, tz - 10], [tx, ty, tz + 2]],
                        "spread": [1.2, 0.6], "words": POOL[i % 7:] + POOL[:i % 7],
                        "tracks": {"p.opacity": [k(0, 1), k(at('L13', 'Words') - 0.5, 1), k(at('L13', 'Words'), 0.35), k(at('L14', 'If'), 0)],
                                   "p.density": [k(0, 0.35), k(at('L08', 'every'), 0.35), k(at('L08', 'work'), 1), k(T1, 1)]}})
    objs += streams
    # streams into the three hero windows
    for j, (x, tw) in enumerate([(-4.6, t_ans), (0.0, at('L10', 'text')), (4.6, t_sum)]):
        objs.append({"id": f"hs{j}", "type": "stream", "seed": 90 + j, "count": 40, "height": 0.14, "speed": 3.0, "glow": 1.2,
                     "points": [[x - 1.6, SY + 12, SZ + 10], [x - 2.2, SY + 4, SZ + 3], [x - 2.05, SY + 1.7, SZ + 0.6], [x - 1.9, SY + 1.62, SZ + 0.1]],
                     "spread": [0.3, 0.2], "words": POOL[j * 3:] + POOL[:j * 3],
                     "tracks": {"p.opacity": [k(0, 0), k(tw - 1.0, 0), k(tw - 0.4, 1), k(tw + 1.6, 1), k(tw + 2.4, 0)]}})
    # labels in the sky over the city for the two scale lines
    objs.append({"id": "lab_speech", "type": "label", "text": "millions of hours of speech → text", "height": 7.0, "weight": 600, "color": "#f4e9d6", "bg": "rgba(6,10,20,0.55)",
                 "p": [0, 72, -10], "tracks": {"p.reveal": [k(0, 0), k(at('L11', 'Millions') + 0.55, 0), k(at('L11', 'text') + 0.4, 1, 'linear')], "opacity": [k(0, 1), k(end('L12') + 0.3, 1), k(at('L13', 'Words') - 0.2, 0)]}})
    objs.append({"id": "lab_search", "type": "label", "text": "billions of searches → written answers", "height": 7.0, "weight": 600, "color": "#ffbf73", "bg": "rgba(6,10,20,0.55)",
                 "p": [0, 61.5, -10], "tracks": {"p.reveal": [k(0, 0), k(at('L12', 'Billions'), 0), k(at('L12', 'words') + 0.2, 1, 'linear')], "opacity": [k(0, 1), k(end('L12') + 0.3, 1), k(at('L13', 'Words') - 0.2, 0)]}})
    # translation: a notice in the sky, its words turn over into Spanish
    t_tr = at('L13', 'red')
    objs.append({"id": "notice", "type": "tiles", "p": [0, 72, 18], "height": 2.1, "gap": 0.35, "enter": "pop", "dur": 0.45, "glow": 0.35, "flipDur": 0.6,
                 "words": [{"w": "shelter", "to": "aviso", "at": at('L13', 'Words') - 0.1, "flipAt": t_tr - 0.15},
                           {"w": "notice", "to": "de refugio", "at": at('L13', 'Words') + 0.05, "flipAt": t_tr},
                           {"w": "open", "to": "abierto", "at": at('L13', 'written'), "flipAt": t_tr + 0.15},
                           {"w": "tonight", "to": "esta noche", "at": at('L13', 'written') + 0.15, "flipAt": t_tr + 0.3}],
                 "outAt": at('L14', 'If') + 0.1, "outDur": 0.7, "outDy": 6})
    objs.append({"id": "lab_lang", "type": "label", "text": "English  →  Spanish", "height": 1.1, "weight": 600, "color": "#f4e9d6", "bg": "rgba(6,10,20,0.55)", "p": [0, 68.6, 18],
                 "tracks": {"p.reveal": [k(0, 0), k(at('L13', 'one'), 0), k(at('L13', 'another') + 0.3, 1, 'linear')], "opacity": [k(0, 1), k(at('L14', 'If'), 1), k(at('L14', 'If') + 0.5, 0)]}})
    # power line at the city edge: pylons, three cables carrying electrons; a fibre beside it carries tokens
    PX = 122.0; pyl = []
    zs = [80, 30, -20, -70, -120, -170]
    for i, z in enumerate(zs):
        legs = []
        for sx in (-1, 1):
            for sz in (-1, 1):
                legs.append({"type": "mesh", "geo": {"type": "box", "args": [0.35, 30, 0.35]}, "p": [sx * 1.6, 15, sz * 1.6], "r": [-sz * 3.5, 0, sx * 3.5], "mat": {"color": "#7d848c", "metalness": 0.7, "roughness": 0.45}})
        arms = [{"type": "mesh", "geo": {"type": "box", "args": [14, 0.4, 0.5]}, "p": [0, 27, 0], "mat": {"color": "#7d848c", "metalness": 0.7, "roughness": 0.45}},
                {"type": "mesh", "geo": {"type": "box", "args": [9, 0.35, 0.45]}, "p": [0, 22, 0], "mat": {"color": "#7d848c", "metalness": 0.7, "roughness": 0.45}}]
        braces = [{"type": "mesh", "geo": {"type": "box", "args": [0.2, 4.6, 0.2]}, "p": [sx * 0.9, 8 + 7 * j, 1.55], "r": [0, 0, sx * 38], "mat": {"color": "#7d848c", "metalness": 0.7, "roughness": 0.45}} for j in range(3) for sx in (-1, 1)]
        pyl.append({"id": f"pylon{i}", "type": "group", "p": [PX, 0, z], "children": legs + arms + braces})
    objs += pyl
    def sag(x, y):
        pts = []
        for i in range(len(zs) - 1):
            za, zb = zs[i], zs[i + 1]
            for s in range(6):
                u = s / 6; pts.append([PX + x, y - 2.2 * math.sin(math.pi * u), za + (zb - za) * u])
        pts.append([PX + x, y, zs[-1]]); return pts
    t_el = at('L14', 'electron'); t_tok = at('L14', 'token')
    for c, (x, y) in enumerate([(-6.5, 26.6), (6.5, 26.6), (-4.2, 21.6), (4.2, 21.6)]):
        objs.append({"id": f"cable{c}", "type": "flowline", "points": sag(x, y), "radius": 0.13, "color": "#7fd4ff", "base": "#3a4a5a", "dashes": 90, "duty": 0.3, "speed": 0.9, "gain": 4,
                     "tracks": {"p.glow": [k(0, 0.0), k(t_el - 0.3, 0.0), k(t_el + 0.3, 1.0), k(T1, 1.0)]}})
    objs.append({"id": "fibre", "type": "stream", "seed": 99, "count": 200, "height": 1.3, "speed": 10, "glow": 1.3,
                 "points": [[PX + 6, 9, 140], [PX + 6, 9.5, 40], [PX + 6, 10, -60], [PX + 6, 10.5, -200]], "spread": [0.5, 0.3], "words": POOL,
                 "tracks": {"p.opacity": [k(0, 0), k(t_tok - 0.4, 0), k(t_tok + 0.25, 1), k(T1, 1)]}})
    objs.append({"id": "lab_energy", "type": "label", "text": "electron stream → energy", "height": 2.4, "weight": 600, "color": "#bfe8ff", "bg": "rgba(6,10,20,0.55)", "anchor": "left", "billboard": True,
                 "p": [PX - 4, 31.5, 26],
                 "tracks": {"p.reveal": [k(0, 0), k(t_el, 0), k(at('L14', 'energy') + 0.3, 1, 'linear')]}})
    objs.append({"id": "lab_intel", "type": "label", "text": "token stream → intelligence", "height": 2.4, "weight": 600, "color": "#ffc27a", "bg": "rgba(6,10,20,0.55)", "anchor": "left", "billboard": True,
                 "p": [PX + 2, 13.4, 34],
                 "tracks": {"p.reveal": [k(0, 0), k(t_tok, 0), k(at('L14', 'intelligence') + 0.3, 1, 'linear')]}})

    # camera
    pos = [k(T0 - 0.9, [70, 120, 150]), k(at('L08', 'every'), [40, 78, 100], 'inOutSine'), k(at('L08', 'work') + 0.4, [12, 58, 52], 'inOutSine'), k(at('L09', 'A') - 0.2, [4, 27, 30], 'inOutSine'),
           k(at('L09', 'search') - 0.1, [-4.6, SY + 0.15, SZ + 4.6], 'inOutQuint'), k(end('L09') - 0.1, [-4.4, SY + 0.1, SZ + 4.3], 'linear'),
           k(at('L10', 'voice') - 0.15, [0.0, SY + 0.15, SZ + 4.4], 'inOutQuint'), k(at('L10', 'long') - 0.25, [0.1, SY + 0.1, SZ + 4.3], 'linear'),
           k(at('L10', 'long') + 0.25, [4.6, SY + 0.15, SZ + 4.4], 'inOutQuint'), k(end('L10') + 0.2, [4.5, SY + 0.1, SZ + 4.6], 'linear'),
           k(end('L10') + 0.9, [6, 30, 34], 'inOutSine'), k(at('L11', 'Millions') + 0.9, [12, 72, 84], 'inOutQuint'), k(end('L12'), [8, 76, 100], 'inOutSine'),
           k(at('L13', 'Words') - 0.1, [0, 72.4, 41], 'inOutQuint'), k(end('L13') + 0.2, [0, 72.2, 39.5], 'linear'),
           k(at('L14', 'electron') - 0.2, [PX + 30, 15, 62], 'inOutQuint'), k(at('L14', 'token') - 0.2, [PX + 27, 14, 56], 'inOutSine'),
           k(end('L14') + 0.3, [PX + 25, 15, 52], 'inOutSine'), k(T1, [PX - 60, 220, 120], 'inExpo')]
    tgt = [k(T0 - 0.9, [0, 10, -20]), k(at('L08', 'every'), [0, 18, -10], 'inOutSine'), k(at('L08', 'work') + 0.4, [0, 24, 0], 'inOutSine'), k(at('L09', 'A') - 0.2, [-2, 22, 5], 'inOutSine'),
           k(at('L09', 'search') - 0.1, [-4.6, SY, SZ], 'inOutQuint'), k(end('L09') - 0.1, [-4.6, SY, SZ], 'linear'),
           k(at('L10', 'voice') - 0.15, [0.0, SY, SZ], 'inOutQuint'), k(at('L10', 'long') - 0.25, [0.0, SY, SZ], 'linear'),
           k(at('L10', 'long') + 0.25, [4.6, SY, SZ], 'inOutQuint'), k(end('L10') + 0.2, [4.6, SY, SZ], 'linear'),
           k(end('L10') + 0.9, [3, 26, 0], 'inOutSine'), k(at('L11', 'Millions') + 0.9, [0, 62, -10], 'inOutQuint'), k(end('L12'), [0, 64, -10], 'inOutSine'),
           k(at('L13', 'Words') - 0.1, [0, 71.2, 18], 'inOutQuint'), k(end('L13') + 0.2, [0, 71.2, 18], 'linear'),
           k(at('L14', 'electron') - 0.2, [PX - 6, 21, 12], 'inOutQuint'), k(at('L14', 'token') - 0.2, [PX - 8, 18, 10], 'inOutSine'),
           k(end('L14') + 0.3, [PX - 8, 18, 8], 'inOutSine'), k(T1, [PX - 40, 0, -60], 'inExpo')]
    return {
        "id": "u2-city", "start": T0, "end": T1, "in": {"dur": 0.9, "mode": "light", "ease": "inOut"},
        "scene": {"background": "#050812", "fog": {"color": "#0b1222", "density": 0.0045}, "envIntensity": 0.35, "exposure": 1.0},
        "post": {"bloom": [k(T0 - 1, 1.4), k(T0 + 0.6, 0.7, 'out'), k(T1 - 1.0, 0.7), k(T1, 1.4, 'in')], "bloomRadius": 0.6, "bloomThreshold": 0.72, "vignette": 0.45, "grain": 0.03},
        "camera": {"fov": [k(T0, 42), k(at('L09', 'search') - 0.1, 40), k(T1, 50)], "position": pos, "target": tgt, "near": 0.1, "far": 2500,
                   "shake": {"amp": 0.03, "freq": 0.25}},
        "lights": [{"type": "hemi", "color": "#7f9cd8", "ground": "#1a1410", "intensity": 0.7},
                   {"type": "dir", "color": "#a9bfff", "intensity": 0.8, "p": [-60, 120, 80], "target": [0, 0, 0], "castShadow": True, "shadow": {"area": 110, "size": 2048, "far": 400}},
                   {"type": "point", "color": "#ffb36b", "intensity": 25, "distance": 16, "p": [0, SY + 1, SZ + 4]}],
        "objects": objs,
    }

def u2b():
    T0, T1 = 77.9, 93.63; R = 10.0
    cities = {"NYC": (40.7, -74), "LON": (51.5, -0.1), "PAR": (48.9, 2.3), "MOS": (55.8, 37.6), "CAI": (30.0, 31.2), "LAG": (6.5, 3.4), "DXB": (25.2, 55.3),
              "DEL": (28.6, 77.2), "SAO": (-23.5, -46.6), "MEX": (19.4, -99.1), "CHI": (41.9, -87.6), "MAD": (40.4, -3.7), "IST": (41.0, 29.0), "JNB": (-26.2, 28.0),
              "BOG": (4.7, -74.1), "TOR": (43.7, -79.4), "BER": (52.5, 13.4), "LIM": (-12.0, -77.0), "NBO": (-1.3, 36.8), "TEH": (35.7, 51.4), "BOM": (19.1, 72.9)}
    import random
    rnd = random.Random(3)
    names = list(cities)
    def arc(a, b, t0, col, w):
        A, B = latlon(*cities[a], R * 1.002), latlon(*cities[b], R * 1.002)
        mid = [(A[i] + B[i]) / 2 for i in range(3)]; m = math.sqrt(sum(v * v for v in mid)); d = math.dist(A, B)
        h = R * 1.03 + 0.22 * d - m
        return {"from": A, "to": B, "up": [v / m for v in mid], "height": round(h, 3), "at": round(t0, 3), "dur": 1.1, "color": col, "width": w}
    t_phys = at('L17', 'physical'); t_cog = at('L17', 'cognitive')
    grid_arcs = [arc(*rnd.sample(names, 2), t_phys - 0.6 + i * 0.03, "#7fd4ff", 0.03) for i in range(26)]
    tok_arcs = [arc(*rnd.sample(names, 2), at('L15', 'processing') - 0.4 + i * 0.018, "#ffa040", 0.032) for i in range(40)]
    tok_arcs2 = [arc(*rnd.sample(names, 2), t_cog - 0.5 + i * 0.012, "#ffc070", 0.04) for i in range(70)]
    earth = {"id": "earth", "type": "group", "r": [8, -18, 0],
             "tracks": {"r": [k(T0, [8, -16, 0], 'linear'), k(T1, [8, -34, 0], 'linear')]},
             "children": [
                 {"id": "globe", "type": "mesh", "geo": {"type": "sphere", "args": [R, 128, 64]},
                  "mat": {"map": "earthDay", "color": "#8899aa", "emissiveMap": "earthNight", "emissive": "#ffc98a", "emissiveIntensity": 2.2, "roughness": 0.8, "metalness": 0.0}},
                 {"id": "atmo", "type": "mesh", "geo": {"type": "sphere", "args": [R * 1.035, 96, 48]}, "mat": {"fresnel": True, "color": "#5d9bff", "power": 2.6, "opacity": 0.9}},
                 {"id": "grid", "type": "arcs", "arcs": grid_arcs, "tracks": {"p.opacity": [k(0, 0.9), k(T1, 0.9)]}},
                 {"id": "tok", "type": "arcs", "arcs": tok_arcs + tok_arcs2},
             ]}
    objs = [{"id": "stars2", "type": "points", "count": 3000, "shell": 400, "size": 1.5, "color": "#e8eeff", "opacity": 0.9, "seed": 14}, earth]
    objs.append({"id": "lab_phys", "type": "label", "text": "physical power", "height": 1.25, "weight": 600, "color": "#bfe8ff", "bg": "rgba(4,6,14,0.55)", "p": [-13.2, 7.0, 2], "anchor": "left",
                  "tracks": {"p.reveal": [k(0, 0), k(t_phys - 0.1, 0), k(at('L17', 'power') + 0.3, 1, 'linear')]}})
    objs.append({"id": "lab_cog", "type": "label", "text": "cognitive power", "height": 1.25, "weight": 600, "color": "#ffc27a", "bg": "rgba(4,6,14,0.55)", "p": [13.2, -7.2, 2], "anchor": "right",
                  "tracks": {"p.reveal": [k(0, 0), k(t_cog - 0.1, 0), k(at('L17', 'power', 2) + 0.3, 1, 'linear')]}})
    pos = [k(T0 - 0.9, [0, 1.5, 11.6]), k(at('L15', 'machines'), [0, 2.4, 16.5], 'inOutSine'), k(end('L15') + 0.3, [0, 3.0, 26], 'inOutSine'),
           k(end('L16') + 0.5, [0, 3.2, 28.5], 'inOutSine'), k(t_phys, [-1.5, 3.0, 30], 'inOutSine'), k(at('L17', 'cognitive') + 0.6, [1.0, 2.6, 29], 'inOutSine'),
           k(end('L17') + 0.2, [0.5, 2.2, 22], 'inOutSine'), k(T1, [0.0, 1.2, 11.2], 'inExpo')]
    tgt = [k(T0 - 0.9, [0, 1.0, 0]), k(end('L15') + 0.3, [0, 1.8, 0]), k(T1 - 1.2, [0, 1.6, 0]), k(T1, [0, 0.6, 0])]
    return {
        "id": "u2-earth", "start": T0, "end": T1, "in": {"dur": 0.9, "mode": "light"},
        "scene": {"background": "#02030a", "envIntensity": 0.2, "exposure": 1.0},
        "post": {"bloom": [k(T0 - 1, 1.5), k(T0 + 0.4, 0.85, 'out'), k(T1 - 1.2, 0.85), k(T1, 1.8, 'in')], "bloomRadius": 0.6, "bloomThreshold": 0.7, "vignette": 0.5, "grain": 0.025},
        "camera": {"fov": [k(T0, 40), k(T1, 34)], "position": pos, "target": tgt, "near": 0.05, "far": 2000},
        "lights": [{"type": "dir", "color": "#fff4e6", "intensity": 1.4, "p": [-40, 10, -30], "target": [0, 0, 0]}, {"type": "ambient", "color": "#223355", "intensity": 0.15}],
        "objects": objs,
    }

def u2(): return [u2a(), u2b()]
