"""Unit 2 - A NEW ERA. Places on the bench: the city miniature at dusk (model scale 1:250, authored in model metres),
a little electricity demo (lamp, fan, radio, and a word screen fed by the token fibre), and a lit desk globe.
Hand-over in: a yellow fibre cable runs along the bench from the data-centre miniature into the city; the camera
follows the tokens along it. Hand-over out: the camera settles on the globe's lit cities, then pans to the desk lamp."""
import math, random
from common import at, start, end, k, Frame, CARD, pcard
from d1 import card, F as F1

FC = Frame([0.42, 0.004, -0.06], 0.004)
POOL = ("answer search voice text summary document translate speech words written language work token Spanish notice "
        "question reply meeting report email code letter message note invoice schedule lesson recipe map route").split()

def latlon(lat, lon, R):
    phi = (lon + 180) / 360 * 2 * math.pi; th = (90 - lat) / 180 * math.pi
    return [round(-R * math.cos(phi) * math.sin(th), 4), round(R * math.cos(th), 4), round(R * math.sin(phi) * math.sin(th), 4)]

def d2():
    T_in = start('N11') - 0.4
    c = []   # city, model metres
    c.append({"type": "mesh", "geo": {"type": "box", "args": [200, 3, 200]}, "p": [0, -1.5, 0], "castShadow": True, "receiveShadow": True, "mat": {"color": "#5d6470", "roughness": 0.8}})
    c.append({"type": "mesh", "geo": {"type": "plane", "args": [198, 198]}, "r": [-90, 0, 0], "p": [0, 0.05, 0], "receiveShadow": True,
              "mat": {"color": "#3a3f48", "roughness": 0.85, "emissiveMap": "streets", "emissive": "#ffffff", "emissiveIntensity": 0.35}})
    c.append({"id": "towers", "type": "inst", "seed": 7, "castShadow": True, "receiveShadow": True,
              "layout": {"grid": [22, 1, 22], "spacing": [9, 1, 9], "skip": [[10, 11, 10, 11], [8, 13, 12, 15]], "keep": 0.9},
              "size": [6.2, 24, 6.2], "sizeJitter": [0.25, 0.8, 0.25], "geo": {"type": "box", "args": [1, 1, 1]},
              "palette": ["#e8dccb", "#d6c7b0", "#9fb3b8", "#c98f6e", "#b9c2c4", "#efe6d6"],
              "mat": {"color": "#ffffff", "map": "facade2", "emissiveMap": "windows2", "emissive": "#ffffff", "emissiveIntensity": 0.9, "roughness": 0.8, "metalness": 0.0},
              "tracks": {"emissive": [k(0, 0.9), k(at('N16', 'Millions') - 0.2, 0.9), k(at('N16', 'speech'), 1.8), k(end('N16'), 1.8), k(end('N16') + 0.6, 0.9)]}})
    c.append({"id": "hero", "type": "mesh", "geo": {"type": "box", "args": [15, 44, 10]}, "p": [0, 22, 0], "castShadow": True, "receiveShadow": True,
              "mat": {"color": "#9fb3b8", "map": "facade2", "emissiveMap": "windows2", "emissive": "#ffffff", "emissiveIntensity": 0.8, "roughness": 0.7}})
    SY, SZ = 22.0, 5.06
    for x in (-4.6, 0.0, 4.6):
        c.append({"type": "mesh", "geo": {"type": "box", "args": [3.9, 2.9, 0.1]}, "p": [x, SY, SZ - 0.02], "mat": {"color": "#1a1e25", "roughness": 0.9}})
        for dy in (-1.48, 1.48):
            c.append({"type": "mesh", "geo": {"type": "box", "args": [4.1, 0.14, 0.25]}, "p": [x, SY + dy, SZ + 0.05], "mat": {"color": "#d9d4cb", "roughness": 0.5}})
    Fn = "Inter"
    t_s = at('N13', 'search'); t_ans = at('N13', 'written')
    c.append({"type": "screen", "p": [-4.6, SY, SZ + 0.1], "size": [3.6, 2.25], "w": 1152, "h": 720, "bg": "#f4f1ea", "radius": 18, "brightness": "#ffffff",
              "ops": [{"op": "rect", "x": 70, "y": 70, "w": 1012, "h": 110, "r": 55, "fill": "#ffffff", "stroke": "#c9c3b6", "lw": 4},
                      {"op": "circle", "x": 130, "y": 125, "r": 22, "stroke": "#7a7366", "lw": 6},
                      {"op": "text", "text": "how far away is the moon?", "x": 180, "y": 146, "font": f"500 58px {Fn}", "fill": "#1c1a16", "at": t_s - 0.3, "type": 26},
                      {"op": "para", "text": "About 384,400 km on average, roughly thirty Earths side by side.", "x": 80, "y": 290, "w": 990, "lh": 84, "font": f"600 64px {Fn}", "fill": "#1c1a16", "at": t_ans - 0.1, "type": 46}]})
    t_v = at('N14', 'voice'); t_doc = at('N14', 'long'); t_sum = at('N14', 'summary')
    c.append({"type": "screen", "p": [0.0, SY, SZ + 0.1], "size": [3.6, 2.25], "w": 1152, "h": 720, "bg": "#f4f1ea", "radius": 18, "brightness": "#ffffff",
              "ops": [{"op": "bars", "x": 90, "y": 220, "n": 60, "step": 16.5, "bw": 9, "min": 16, "max": 170, "fill": "#d0661a", "seed": 4, "at": t_v - 0.4},
                      {"op": "para", "text": "“Meet me at the station at six.”", "x": 80, "y": 470, "w": 990, "lh": 84, "font": f"600 64px {Fn}", "fill": "#1c1a16", "at": at('N14', 'text') - 0.1, "type": 40}]})
    doc = [{"op": "rect", "x": 80, "y": 70 + i * 34, "w": 990 - (i * 137 % 260), "h": 14, "fill": "#b9b2a4", "at": t_doc - 0.3, "until": t_sum + 0.2} for i in range(18)]
    c.append({"type": "screen", "p": [4.6, SY, SZ + 0.1], "size": [3.6, 2.25], "w": 1152, "h": 720, "bg": "#f4f1ea", "radius": 18, "brightness": "#ffffff",
              "ops": doc + [{"op": "text", "text": "Summary", "x": 80, "y": 140, "font": f"700 64px {Fn}", "fill": "#b5520f", "at": t_sum + 0.2},
                            {"op": "para", "text": "Rent rises 4% in May. Repairs are paid by the owner.", "x": 80, "y": 260, "w": 990, "lh": 84, "font": f"600 64px {Fn}", "fill": "#1c1a16", "at": t_sum + 0.35, "type": 60}]})
    R = random.Random(5)
    for i in range(12):
        tx, tz = R.uniform(-80, 80), R.uniform(-80, 80); ty = R.uniform(8, 40)
        c.append({"id": f"cs{i}", "type": "stream", "seed": 60 + i, "count": 60, "height": 1.1, "speed": 14, "glow": 0.3,
                  "points": [[-160 + R.uniform(-20, 20), 60, 40 + R.uniform(-30, 30)], [tx * 0.5 - 60, 70, tz * 0.4], [tx, ty + 25, tz - 10], [tx, ty, tz + 2]],
                  "spread": [1.2, 0.6], "words": POOL[i % 7:] + POOL[:i % 7],
                  "tracks": {"p.opacity": [k(0, 0), k(start('N12') - 0.3, 0), k(start('N12') + 0.4, 1), k(end('N16') + 0.5, 1), k(end('N16') + 1.0, 0.3), k(end('N18') + 0.5, 0)]}})
    for j, (x, tw) in enumerate([(-4.6, t_ans), (0.0, at('N14', 'text')), (4.6, t_sum)]):
        c.append({"type": "stream", "seed": 90 + j, "count": 34, "height": 0.16, "speed": 3.0, "glow": 0.4,
                  "points": [[x - 1.6, SY + 12, SZ + 10], [x - 2.2, SY + 4, SZ + 3], [x - 2.05, SY + 1.7, SZ + 0.6], [x - 1.9, SY + 1.62, SZ + 0.1]], "spread": [0.3, 0.2], "words": POOL[j * 3:] + POOL[:j * 3],
                  "tracks": {"p.opacity": [k(0, 0), k(tw - 1.0, 0), k(tw - 0.4, 1), k(tw + 1.6, 1), k(tw + 2.4, 0)]}})
    t_tr = at('N15', 'red')
    c.append({"id": "notice", "type": "tiles", "p": [0, 70, 30], "height": 2.6, "gap": 0.45, "enter": "pop", "dur": 0.45, "glow": 0.15, "flipDur": 0.6,
              "words": [{"w": "shelter", "to": "aviso", "at": start('N15') - 0.1, "flipAt": t_tr - 0.15}, {"w": "notice", "to": "de refugio", "at": start('N15') + 0.05, "flipAt": t_tr},
                        {"w": "open", "to": "abierto", "at": at('N15', 'written'), "flipAt": t_tr + 0.15}, {"w": "tonight", "to": "esta noche", "at": at('N15', 'written') + 0.15, "flipAt": t_tr + 0.3}],
              "outAt": end('N15') + 0.5, "outDur": 0.6, "outDy": 5})
    # power line at the city edge beside a fibre that carries tokens
    PX = 112.0; zs = [80, 40, 0, -40, -80]
    for i, z in enumerate(zs):
        parts = [{"type": "mesh", "geo": {"type": "box", "args": [0.5, 30, 0.5]}, "p": [sx * 1.6, 15, sz * 1.6], "r": [-sz * 3.5, 0, sx * 3.5], "mat": {"color": "#9aa1a8", "metalness": 0.6, "roughness": 0.4}} for sx in (-1, 1) for sz in (-1, 1)]
        parts += [{"type": "mesh", "geo": {"type": "box", "args": [14, 0.5, 0.6]}, "p": [0, 27, 0], "mat": {"color": "#9aa1a8", "metalness": 0.6, "roughness": 0.4}},
                  {"type": "mesh", "geo": {"type": "box", "args": [9, 0.45, 0.5]}, "p": [0, 22, 0], "mat": {"color": "#9aa1a8", "metalness": 0.6, "roughness": 0.4}}]
        c.append({"type": "group", "p": [PX, 0, z], "children": parts})
    def sag(x, y):
        pts = []
        for i in range(len(zs) - 1):
            for s in range(6):
                u = s / 6; pts.append([PX + x, y - 2.2 * math.sin(math.pi * u), zs[i] + (zs[i + 1] - zs[i]) * u])
        pts.append([PX + x, y, zs[-1]]); return pts
    t_el = at('N18', 'electron'); t_tok = at('N18', 'token')
    for ci, (x, y) in enumerate([(-6.5, 26.6), (6.5, 26.6), (-4.2, 21.6), (4.2, 21.6)]):
        c.append({"type": "flowline", "points": sag(x, y), "radius": 0.3, "color": "#7fd4ff", "base": "#4a5866", "dashes": 50, "duty": 0.3, "speed": 0.9, "gain": 3,
                  "tracks": {"p.glow": [k(0, 0.0), k(t_el - 0.3, 0.0), k(t_el + 0.3, 1.0), k(500, 1.0)]}})
    c.append({"type": "stream", "seed": 99, "count": 90, "height": 1.6, "speed": 10, "glow": 0.3, "points": [[PX + 8, 6, 90], [PX + 8, 6.5, 30], [PX + 8, 7, -30], [PX + 8, 7.5, -90]], "spread": [0.5, 0.3], "words": POOL,
              "tracks": {"p.opacity": [k(0, 0), k(t_tok - 0.4, 0), k(t_tok + 0.25, 1), k(end('N19') + 1, 1), k(end('N19') + 1.5, 0)]}})
    objs = [{"id": "city", "type": "group", "p": FC.p, "s": FC.s, "children": c}]

    # the fibre along the bench from the hall into the city: the hand-over
    fibre_pts = [[-0.82, 0.006, 0.33], [-0.6, 0.006, 0.36], [-0.3, 0.006, 0.3], [-0.05, 0.006, 0.22], [0.1, 0.03, 0.15], [0.2, 0.12, 0.05]]
    objs.append({"type": "mesh", "geo": {"type": "tube", "points": fibre_pts, "radius": 0.004, "segments": 120}, "castShadow": True, "mat": {"color": "#e8b21a", "roughness": 0.5}})
    objs.append({"id": "fibreTok", "type": "stream", "seed": 3, "count": 70, "height": 0.009, "speed": 0.22, "glow": 0.2, "points": [[x, y + 0.008, z] for x, y, z in fibre_pts], "spread": [0.002, 0.001],
                 "words": ["every", "token", "goes", "to", "work", "new", "era", "answer", "text", "words"],
                 "tracks": {"p.opacity": [k(0, 0), k(T_in - 0.5, 0), k(T_in + 0.3, 1), k(500, 1)]}})
    # electricity demo on the bench to the right of the city: one wire, three appliances; then a token fibre to a word screen
    EX, EZ = 1.0, 0.22; t_job = at('N19', 'job'); t_plug = at('N19', 'plugged'); t_lang = at('N19', 'language')
    wire = [[0.86, 0.004, -0.05], [0.9, 0.004, 0.1], [0.95, 0.004, 0.2], [1.02, 0.004, 0.24], [1.12, 0.004, 0.24], [1.2, 0.004, 0.2]]
    objs.append({"type": "flowline", "points": wire, "radius": 0.0025, "color": "#7fd4ff", "base": "#2b3036", "dashes": 18, "duty": 0.3, "speed": 0.8, "gain": 3,
                 "tracks": {"p.glow": [k(0, 0), k(t_job - 0.4, 0), k(t_job, 1), k(500, 1)]}})
    lamp_on = [k(0, 0), k(t_job + 0.1, 0), k(t_job + 0.3, 2.5)]; fan_spin = [k(0, [0, 0, 0]), k(t_plug - 0.2, [0, 0, 0], 'linear'), k(t_plug + 6, [0, 0, 2600], 'in')]
    objs.append({"id": "lampMini", "type": "group", "p": [0.98, 0, 0.255], "children": [
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.012, 0.015, 0.004, 24]}, "p": [0, 0.002, 0], "castShadow": True, "mat": {"color": "#2c2c2c", "roughness": 0.4}},
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.0015, 0.0015, 0.04, 8]}, "p": [0, 0.022, 0], "mat": {"color": "#b0a080", "metalness": 0.8, "roughness": 0.3}},
        {"type": "mesh", "geo": {"type": "cone", "args": [0.014, 0.016, 24, 1, True]}, "p": [0, 0.046, 0], "r": [180, 0, 0], "castShadow": True, "mat": {"color": "#e8dcc4", "roughness": 0.7, "side": "double"}},
        {"id": "miniBulb", "type": "mesh", "geo": {"type": "sphere", "args": [0.005, 16, 8]}, "p": [0, 0.04, 0], "mat": {"color": "#fff3cf", "emissive": "#ffd38a", "emissiveIntensity": 0}, "tracks": {"emissive": lamp_on}}]})
    objs.append({"id": "fan", "type": "group", "p": [1.07, 0, 0.255], "children": [
        {"type": "mesh", "geo": {"type": "box", "args": [0.02, 0.004, 0.012]}, "p": [0, 0.002, 0], "castShadow": True, "mat": {"color": "#3a5f7a", "roughness": 0.4}},
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.0015, 0.0015, 0.024, 8]}, "p": [0, 0.016, 0], "mat": {"color": "#9a9a9a", "metalness": 0.8}},
        {"type": "group", "p": [0, 0.03, 0.002], "tracks": {"r": fan_spin}, "children": [
            {"type": "mesh", "geo": {"type": "box", "args": [0.028, 0.006, 0.001]}, "r": [0, 0, a], "castShadow": True, "mat": {"color": "#d8d2c6", "roughness": 0.5}} for a in (0, 60, 120)]}]})
    objs.append({"id": "radioMini", "type": "group", "p": [1.15, 0, 0.245], "children": [
        {"type": "mesh", "geo": {"type": "roundbox", "args": [0.036, 0.022, 0.014, 0.003]}, "p": [0, 0.011, 0], "castShadow": True, "mat": {"color": "#a8432c", "roughness": 0.45}},
        {"type": "mesh", "geo": {"type": "circle", "args": [0.006, 24]}, "p": [-0.008, 0.011, 0.0071], "mat": {"color": "#e9dfc8"}},
        {"id": "dial", "type": "mesh", "geo": {"type": "box", "args": [0.012, 0.005, 0.001]}, "p": [0.009, 0.013, 0.0072], "mat": {"color": "#fff1c8", "emissive": "#ffcc77", "emissiveIntensity": 0},
         "tracks": {"emissive": [k(0, 0), k(t_plug + 0.2, 0), k(t_plug + 0.4, 2.2)]}}]})
    tfib = [[0.86, 0.004, -0.02], [0.96, 0.004, 0.14], [1.1, 0.004, 0.16], [1.24, 0.004, 0.12], [1.3, 0.004, 0.08]]
    objs.append({"type": "mesh", "geo": {"type": "tube", "points": tfib, "radius": 0.0025, "segments": 80}, "mat": {"color": "#e8b21a", "roughness": 0.5}})
    objs.append({"type": "stream", "seed": 6, "count": 40, "height": 0.006, "speed": 0.08, "glow": 0.2, "points": [[x, y + 0.005, z] for x, y, z in tfib], "spread": [0.001, 0.001], "words": POOL,
                 "tracks": {"p.opacity": [k(0, 0), k(at('N19', 'Tokens') - 0.3, 0), k(at('N19', 'Tokens') + 0.3, 1), k(500, 1)]}})
    objs.append({"type": "screen", "p": [1.31, 0.03, 0.06], "r": [-8, -30, 0], "size": [0.07, 0.044], "w": 1120, "h": 704, "bg": "#f4f1ea", "radius": 30, "brightness": "#ffffff",
                 "ops": [{"op": "text", "text": "letters · answers", "x": 70, "y": 170, "font": f"700 96px {Fn}", "fill": "#1c1a16", "at": t_lang - 0.6},
                         {"op": "text", "text": "translations · code", "x": 70, "y": 330, "font": f"700 96px {Fn}", "fill": "#1c1a16", "at": t_lang - 0.3},
                         {"op": "text", "text": "reports · lessons", "x": 70, "y": 490, "font": f"700 96px {Fn}", "fill": "#b5520f", "at": t_lang}]})
    objs.append({"type": "mesh", "geo": {"type": "box", "args": [0.076, 0.05, 0.004]}, "p": [1.31, 0.03, 0.057], "r": [-8, -30, 0], "castShadow": True, "mat": {"color": "#2a2a2c", "roughness": 0.4}})
    # the desk globe (lit cities), grid arcs and token arcs
    GX = 1.62; GR = 0.12; GY = 0.215
    cities = {"NYC": (40.7, -74), "LON": (51.5, -0.1), "PAR": (48.9, 2.3), "MOS": (55.8, 37.6), "CAI": (30.0, 31.2), "LAG": (6.5, 3.4), "DXB": (25.2, 55.3), "DEL": (28.6, 77.2), "SAO": (-23.5, -46.6),
              "MEX": (19.4, -99.1), "CHI": (41.9, -87.6), "MAD": (40.4, -3.7), "IST": (41.0, 29.0), "JNB": (-26.2, 28.0), "BOG": (4.7, -74.1), "TOR": (43.7, -79.4), "BER": (52.5, 13.4), "LIM": (-12.0, -77.0), "NBO": (-1.3, 36.8), "TEH": (35.7, 51.4), "BOM": (19.1, 72.9)}
    rnd = random.Random(3); names = list(cities); RR = 1.0
    def arc(a, b, t0, col, w):
        A, B = latlon(*cities[a], RR * 1.002), latlon(*cities[b], RR * 1.002); mid = [(A[i] + B[i]) / 2 for i in range(3)]; mm = math.sqrt(sum(v * v for v in mid)); d = math.dist(A, B)
        return {"from": A, "to": B, "up": [v / mm for v in mid], "height": round(RR * 1.03 + 0.22 * d - mm, 4), "at": round(t0, 3), "dur": 1.1, "color": col, "width": w}
    t_phys = at('N22', 'physical'); t_cog = at('N22', 'cognitive')
    grid_arcs = [arc(*rnd.sample(names, 2), t_phys - 0.6 + i * 0.03, "#7fd4ff", 0.006) for i in range(24)]
    tok_arcs = [arc(*rnd.sample(names, 2), at('N20', 'processing') - 0.4 + i * 0.02, "#ffa040", 0.006) for i in range(30)] + [arc(*rnd.sample(names, 2), t_cog - 0.5 + i * 0.012, "#ffc070", 0.008) for i in range(60)]
    objs.append({"id": "globeStand", "type": "group", "p": [GX, 0, -0.05], "children": [
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.07, 0.085, 0.02, 48]}, "p": [0, 0.01, 0], "castShadow": True, "receiveShadow": True, "mat": {"map": "wood", "roughness": 0.45}},
        {"type": "mesh", "geo": {"type": "cyl", "args": [0.008, 0.012, 0.075, 16]}, "p": [0, 0.055, 0], "castShadow": True, "mat": {"color": "#b08a4a", "metalness": 0.9, "roughness": 0.3}},
        {"type": "mesh", "geo": {"type": "torus", "args": [GR * 1.06, 0.0035, 12, 96]}, "p": [0, GY, 0], "r": [0, 90, 23], "castShadow": True, "mat": {"color": "#b08a4a", "metalness": 0.9, "roughness": 0.3}},
        {"type": "group", "p": [0, GY, 0], "r": [23, 0, 0], "children": [{"type": "group", "s": GR, "tracks": {"r": [k(0, [0, 150, 0], 'linear'), k(start('N20') - 1, [0, 150, 0], 'linear'), k(end('N22') + 2, [0, 112, 0], 'linear')]}, "children": [
            {"type": "mesh", "geo": {"type": "sphere", "args": [1.0, 128, 64]}, "castShadow": True, "mat": {"map": "earthDay", "color": "#d8dde2", "emissiveMap": "earthNight", "emissive": "#ffb860", "emissiveIntensity": 1.1, "roughness": 0.3, "metalness": 0.0}},
            {"type": "arcs", "arcs": grid_arcs}, {"type": "arcs", "arcs": tok_arcs}]}]}]})
    # camera
    SC = lambda v: FC.w(v)
    pos = [k(T_in, F1.w([4, 10, 13]), 'inOutSine'), k(at('N11', 'new') - 0.3, [-0.4, 0.12, 0.62], 'inOutSine'), k(start('N12') + 0.4, [0.3, 0.42, 0.78], 'inOutSine'),
           k(at('N13', 'search') - 0.3, SC([-4.6, SY + 0.15, SZ + 5.2]), 'inOutQuint'), k(end('N13') - 0.1, SC([-4.5, SY + 0.1, SZ + 4.8]), 'linear'),
           k(at('N14', 'voice') - 0.15, SC([0.0, SY + 0.15, SZ + 5.0]), 'inOutQuint'), k(at('N14', 'long') - 0.25, SC([0.1, SY + 0.1, SZ + 4.9]), 'linear'),
           k(at('N14', 'long') + 0.25, SC([4.6, SY + 0.15, SZ + 5.0]), 'inOutQuint'), k(end('N14') + 0.2, SC([4.5, SY + 0.1, SZ + 5.2]), 'linear'),
           k(start('N15') - 0.1, SC([0, 74, 64]), 'inOutQuint'), k(end('N15') + 0.2, SC([0, 73, 60]), 'linear'),
           k(start('N16') + 0.3, [0.42, 0.33, 0.85], 'inOutSine'), k(end('N17') - 0.2, [0.4, 0.3, 0.8], 'inOutSine'),
           k(at('N18', 'electron') - 0.3, SC([150, 28, 120]), 'inOutQuint'), k(end('N18') + 0.2, SC([152, 26, 112]), 'inOutSine'),
           k(start('N19') + 0.3, [1.05, 0.12, 0.62], 'inOutSine'), k(end('N19') + 0.1, [1.14, 0.12, 0.56], 'inOutSine'),
           k(start('N20') + 0.3, [GX + 0.02, 0.26, 0.55], 'inOutSine'), k(end('N21') + 0.2, [GX, 0.25, 0.5], 'inOutSine'), k(end('N22') + 0.4, [GX - 0.02, 0.27, 0.6], 'inOutSine')]
    tgt = [k(T_in, F1.w([0, 3.4, -7]), 'inOutSine'), k(at('N11', 'new') - 0.3, [-0.3, 0.02, 0.3], 'inOutSine'), k(start('N12') + 0.4, [0.42, 0.06, -0.06], 'inOutSine'),
           k(at('N13', 'search') - 0.3, SC([-4.6, SY, SZ]), 'inOutQuint'), k(end('N13') - 0.1, SC([-4.6, SY, SZ]), 'linear'),
           k(at('N14', 'voice') - 0.15, SC([0.0, SY, SZ]), 'inOutQuint'), k(at('N14', 'long') - 0.25, SC([0.0, SY, SZ]), 'linear'),
           k(at('N14', 'long') + 0.25, SC([4.6, SY, SZ]), 'inOutQuint'), k(end('N14') + 0.2, SC([4.6, SY, SZ]), 'linear'),
           k(start('N15') - 0.1, SC([0, 68, 30]), 'inOutQuint'), k(end('N15') + 0.2, SC([0, 68, 30]), 'linear'),
           k(start('N16') + 0.3, [0.42, 0.06, 0.1], 'inOutSine'), k(end('N17') - 0.2, [0.42, 0.06, 0.12], 'inOutSine'),
           k(at('N18', 'electron') - 0.3, SC([108, 18, 10]), 'inOutQuint'), k(end('N18') + 0.2, SC([108, 18, 0]), 'inOutSine'),
           k(start('N19') + 0.3, [1.1, 0.03, 0.2], 'inOutSine'), k(end('N19') + 0.1, [1.18, 0.03, 0.18], 'inOutSine'),
           k(start('N20') + 0.3, [GX, GY, -0.05], 'inOutSine'), k(end('N21') + 0.2, [GX, GY, -0.05], 'inOutSine'), k(end('N22') + 0.4, [GX, GY - 0.02, -0.05], 'inOutSine')]
    C = lambda *a, **kw: objs.append(pcard(a[0], a[1], pos, tgt, *a[2:], **kw))
    C("c_era", "a new era", at('N11', 'new') - 0.05, start('N13') - 0.5, sy=-0.45, d=0.4, rel=0.05, ink="#8a3f06")
    C("c_speech", "millions of hours of speech → text", at('N16', 'Millions'), end('N16') + 0.4, sy=-0.3, d=0.45, rel=0.04)
    C("c_search", "billions of searches → written answers", at('N16', 'Billions'), end('N16') + 0.4, sy=-0.6, d=0.45, rel=0.04, ink="#8a3f06")
    C("c_tasks", "whole tasks:\na contract read · two bids compared", at('N17', 'whole'), end('N17') + 0.3, sy=-0.4, d=0.45, rel=0.04)
    C("c_energy", "electron stream → energy", t_el, end('N18') + 0.2, sx=-0.3, sy=0.42, d=0.3, rel=0.04, ink="#1f5f86")
    C("c_intel", "token stream → intelligence", t_tok, end('N18') + 0.2, sx=0.2, sy=-0.42, d=0.3, rel=0.04, ink="#8a3f06")
    C("c_power", "electricity: whatever we plug in", at('N19', 'Electricity'), at('N19', 'Tokens') - 0.2, sy=0.42, d=0.4, rel=0.04, ink="#1f5f86")
    C("c_lang", "tokens: anything that runs on language", at('N19', 'Tokens'), end('N19') + 0.3, sy=0.42, d=0.4, rel=0.04, ink="#8a3f06")
    C("c_phys", "physical power", t_phys - 0.1, end('N22') + 0.4, sx=-0.45, sy=-0.45, d=0.35, ink="#1f5f86")
    C("c_cog", "cognitive power", t_cog - 0.1, end('N22') + 0.4, sx=0.45, sy=-0.45, d=0.35, ink="#8a3f06")
    return objs, pos, tgt, []
