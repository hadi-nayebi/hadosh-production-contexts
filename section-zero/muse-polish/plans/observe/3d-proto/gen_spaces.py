#!/usr/bin/env python3
"""P029 v3 — fabricated, structured, SEEDED data sets for the nested local spaces + the curve maths
that turns them into 3D lines (roads that run to infinity, asymptotic on-ramp merges).

PROTOTYPE / REFERENCE, not a final asset. The numbers are FABRICATED and ILLUSTRATIVE: they are
plausible orderings (a galleon is older and bigger than a kayak), not measurements and not real
embedding values. Same seed -> byte-identical output.

Writes (next to this file):
  data/boat_space.json            boat types x 8 properties, the 3 slot-reel spins, local coords per spin
  data/things_people_make.json    members (boat, house, boatness, houseness, ...) on size/price/age
  data/inventions.json            members on novelty/usefulness/complexity; "things people make" sits near "inventions"
  data/world.json                 where each local space sits in the whole token space (sphere of arms, ~12 origins/arm)
  data/curves_space3d.json        the curves as TOOL-3DLINE `polyline` prims (literal 3D points + width) for P032
  proof/proof_scene.json          a muse-scene/2 file the player renders today (static camera, curves projected to
                                  SVG `path` nodes, draw-on tracks) -> review.py, fast lane

Usage: python3 gen_spaces.py   (no Blender, no network, ~0.1 s)
"""
import json, math, random, pathlib

HERE = pathlib.Path(__file__).resolve().parent
SEED = 29
R = random.Random(SEED)

def rnd(x, n=4): return round(x, n)
def v_add(a, b): return [a[i] + b[i] for i in range(3)]
def v_sub(a, b): return [a[i] - b[i] for i in range(3)]
def v_mul(a, s): return [a[i] * s for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)) or 1.0; return [x / l for x in a]
def length(a): return math.sqrt(dot(a, a))

# =====================================================================================  1. data sets
PROPS = ["size", "speed", "cost", "age", "material", "cargo", "crew", "range"]
PROP_NOTE = {"size": "small -> large", "speed": "slow -> fast", "cost": "cheap -> expensive",
             "age": "recent -> old design", "material": "natural (wood, hide) -> engineered (steel, composite)",
             "cargo": "carries little -> carries a lot", "crew": "one person -> many", "range": "near shore -> ocean"}
# the 12 boats that already have word chips in the video (B031 word map) + their fabricated values (0..1)
BOATS = {
    "canoe":      [0.10, 0.22, 0.06, 0.92, 0.08, 0.12, 0.10, 0.15],
    "kayak":      [0.06, 0.30, 0.08, 0.80, 0.30, 0.05, 0.03, 0.14],
    "coracle":    [0.04, 0.06, 0.03, 0.97, 0.02, 0.08, 0.03, 0.05],
    "longship":   [0.55, 0.50, 0.40, 0.90, 0.06, 0.45, 0.70, 0.75],
    "trireme":    [0.60, 0.55, 0.55, 0.99, 0.07, 0.30, 0.95, 0.55],
    "galleon":    [0.92, 0.40, 0.85, 0.86, 0.05, 0.92, 1.00, 0.95],
    "carrack":    [0.85, 0.36, 0.78, 0.89, 0.05, 0.88, 0.85, 0.92],
    "runabout":   [0.18, 0.72, 0.30, 0.15, 0.75, 0.10, 0.10, 0.25],
    "speedboat":  [0.25, 0.96, 0.45, 0.10, 0.80, 0.08, 0.12, 0.35],
    "yacht":      [0.75, 0.70, 1.00, 0.08, 0.90, 0.25, 0.45, 0.85],
    "houseboat":  [0.55, 0.08, 0.55, 0.35, 0.60, 0.40, 0.20, 0.08],
    "hovercraft": [0.40, 0.78, 0.65, 0.12, 0.95, 0.35, 0.25, 0.30],
}
LABELLED = ["canoe", "galleon", "yacht", "houseboat", "speedboat", "kayak"]   # a handful named on screen
SPINS = [["size", "speed", "age"], ["cost", "material", "cargo"], ["speed", "crew", "range"]]

def unlabelled_members(base, n, spread, seed):
    """Fabricated extra members: seeded jitter around the named ones, so clusters come from data."""
    r = random.Random(seed); out = []
    names = list(base)
    for k in range(n):
        parent = names[k % len(names)]
        vals = [min(1.0, max(0.0, v + r.gauss(0, spread))) for v in base[parent]]
        out.append({"id": f"{parent}~{k:02d}", "near": parent, "values": [rnd(v, 3) for v in vals]})
    return out

def local_coords(values, props, picks, scale):
    """Local 3D position = (value - 0.5) * scale on the 3 picked properties (one space, three of many axes)."""
    return [rnd((values[props.index(p)] - 0.5) * scale) for p in picks]

boat_unl = unlabelled_members(BOATS, 30, 0.07, SEED + 1)
boat_space = {
    "_note": "FABRICATED, ILLUSTRATIVE data (P029 prototype). Plausible orderings only; not measured, not real embeddings.",
    "seed": SEED, "space": "boats", "props": PROPS, "prop_meaning": PROP_NOTE,
    "spins": SPINS, "scale": 2.0, "labelled": LABELLED,
    "members": [{"id": k, "values": v} for k, v in BOATS.items()] + boat_unl,
}
for m in boat_space["members"]:
    m["local"] = [local_coords(m["values"], PROPS, s, boat_space["scale"]) for s in SPINS]

TPM_PROPS = ["size", "price", "age"]
TPM = {   # things people make, on size / price / age
    "boat": [0.55, 0.55, 0.60], "house": [0.80, 0.85, 0.55], "boatness": [0.50, 0.45, 0.62],
    "houseness": [0.74, 0.70, 0.52], "car": [0.45, 0.60, 0.20], "bridge": [0.97, 0.98, 0.50],
    "chair": [0.12, 0.10, 0.65], "cup": [0.03, 0.02, 0.85], "phone": [0.05, 0.40, 0.05],
    "book": [0.06, 0.06, 0.70], "tool": [0.08, 0.10, 0.90], "road": [0.95, 0.80, 0.70],
}
tpm = {"_note": boat_space["_note"], "seed": SEED, "space": "things people make", "props": TPM_PROPS, "scale": 2.2,
       "labelled": ["boat", "house", "boatness", "houseness"],
       "members": [{"id": k, "values": v} for k, v in TPM.items()] + unlabelled_members(TPM, 24, 0.08, SEED + 2)}
for m in tpm["members"]:
    m["local"] = local_coords(m["values"], TPM_PROPS, TPM_PROPS, tpm["scale"])

INV_PROPS = ["novelty", "usefulness", "complexity"]
INV = {"inventions": [0.80, 0.80, 0.60], "things people make": [0.70, 0.82, 0.55],   # close: near-synonymous here
       "wheel": [0.30, 0.95, 0.15], "printing press": [0.55, 0.90, 0.55], "telephone": [0.70, 0.88, 0.70],
       "engine": [0.65, 0.90, 0.85], "lightbulb": [0.60, 0.85, 0.45], "computer": [0.95, 0.95, 0.98]}
inv = {"_note": boat_space["_note"], "seed": SEED, "space": "inventions", "props": INV_PROPS, "scale": 2.2,
       "labelled": ["inventions", "things people make"],
       "members": [{"id": k, "values": v} for k, v in INV.items()] + unlabelled_members(INV, 16, 0.08, SEED + 3)}
for m in inv["members"]:
    m["local"] = local_coords(m["values"], INV_PROPS, INV_PROPS, inv["scale"])
a, b = [x - 0.5 for x in INV["inventions"]], [x - 0.5 for x in INV["things people make"]]
inv["cos_things_people_make_vs_inventions"] = rnd(dot(a, b) / (length(a) * length(b)), 3)

# ---- the whole token space: a sphere growing in all directions, lightning-like arms, ~12 origins per arm
ARMS = ["things people make", "nature", "things people do", "qualities", "people", "time & places"]
def fib_dir(k, n):
    y = 1 - 2 * (k + 0.5) / n; r = math.sqrt(1 - y * y); th = math.pi * (3 - math.sqrt(5)) * k
    return [math.cos(th) * r, y, math.sin(th) * r]
world = {"_note": boat_space["_note"], "seed": SEED, "centre": [0, 0, 0], "arms": []}
wr = random.Random(SEED + 4)
for k, name in enumerate(ARMS):
    d = fib_dir(k, len(ARMS)); p = [0.0, 0.0, 0.0]; origins = []
    for j in range(12):
        step = 1.6 + 0.8 * wr.random()
        kink = norm([d[i] + wr.gauss(0, 0.35) for i in range(3)])     # lightning-like: each hop turns a little
        p = v_add(p, v_mul(kink, step)); origins.append([rnd(x, 3) for x in p])
    world["arms"].append({"name": name, "dir": [rnd(x) for x in d], "origins": origins,
                          "visited": [] if k else ["things people make@6", "boats@11", "inventions@3"]})

# =====================================================================================  2. curve maths
#  ROAD TO INFINITY (one lane):  u in [0, 1)
#     x(u) = k * tan(pi/2 * u)                distance along the road axis a -> infinity as u -> 1
#     w(u) = w0 * (1 - u)                     lateral offset from the bundle centre line; equivalently
#                                             w(x) = w0 * (1 - (2/pi) * atan(x / k))  -> 0 asymptotically
#     r(u) = S + a * x(u) + o * w(u)          (S: start of the lane, a: unit road axis, o: unit lateral dir)
#  so every lane approaches the centre line like y = 1 - (2/pi) atan(x) (never touches, never kinks), and
#  under perspective the whole bundle runs into one vanishing point = "runs off to infinity".
#  MERGE / ON-RAMP: the arrow shaft (tail Q -> tip) joins its lane with a cubic Hermite segment that matches
#  tangents at both ends (C1): at Q the tangent is the shaft direction (pointing back, away from the tip),
#  at the lane start S the tangent is dr/du at u=0 = a*k*pi/2 - o*w0 (normalised, scaled to the segment).
#  Bundle "thins into one line": past u_merge the lanes are within line width of each other, so from there
#  ONE thicker road is drawn on the centre line (width = existing arrow 6 px); before it, each lane at 2.6 px.
def road(S, a, o, w0, k, umax=0.985, n=36):
    pts = []
    for i in range(n + 1):
        u = umax * (i / n) ** 0.8                 # a little denser near the start where the lane bends
        x = k * math.tan(math.pi / 2 * u)
        pts.append(v_add(v_add(S, v_mul(a, x)), v_mul(o, w0 * (1 - u))))
    return pts

def hermite(p0, m0, p1, m1, n=12):
    out = []
    for i in range(n + 1):
        t = i / n; h00 = 2*t**3 - 3*t**2 + 1; h10 = t**3 - 2*t**2 + t; h01 = -2*t**3 + 3*t**2; h11 = t**3 - t**2
        out.append([h00*p0[j] + h10*m0[j] + h01*p1[j] + h11*m1[j] for j in range(3)])
    return out

# boat space sits at the origin; the road axis a points "back" toward things people make
A = norm([0.30, 1.0, 0.16])
SIDE = norm(cross(A, [0, 0, 1])); UPV = cross(SIDE, A)
K = 1.6          # road "softness": larger k = longer, gentler merge
H_RAMP = 1.3     # on-ramp (Hermite) length along the axis

def arrow_curve(tip, idx, n):
    """tip -> straight shaft -> Hermite on-ramp -> asymptotic lane. Returned tip-first."""
    rr = random.Random(900 + idx)
    # lane sits on the SAME side of the bundle as its tip (lateral part of the tip, seeded jitter): shaft,
    # on-ramp and lane then lie nearly in one plane, so no ramp has to cross the bundle (no S-bends)
    lat = v_sub(tip, v_mul(A, dot(tip, A)))
    ang = math.atan2(dot(lat, UPV), dot(lat, SIDE)) + rr.uniform(-0.15, 0.15)
    ring = norm(v_add(v_mul(SIDE, math.cos(ang)), v_mul(UPV, math.sin(ang))))
    w0 = 0.35 + 0.25 * rr.random()
    b = 1.5 + 0.4 * rr.random()
    Q = v_add(v_mul(A, -b), v_mul(ring, w0 * 1.15))     # tail: well behind the local origin, NOT at it
    C0 = v_mul(A, -(b + H_RAMP))                         # lane start on the bundle axis (axis = -A)
    S = v_add(C0, v_mul(ring, w0))
    shaft = [v_add(tip, v_mul(v_sub(Q, tip), i / 6)) for i in range(7)]
    m0 = v_mul(norm(v_sub(Q, tip)), H_RAMP * 1.2)
    m1 = v_mul(norm(v_sub(v_mul(A, -K * math.pi / 2), v_mul(ring, w0))), H_RAMP * 1.2)
    ramp = hermite(Q, m0, S, m1)[1:]
    lane = road(C0, v_mul(A, -1), ring, w0, K)[1:]
    return shaft + ramp + lane, {"tail": Q, "lane_start": S, "w0": w0, "ring": ring}

SPIN0 = 0
curves = []
members = boat_space["members"]
for i, m in enumerate(members):
    tip = m["local"][SPIN0]
    pts, info = arrow_curve(tip, i, len(members))
    curves.append({"id": "ray-" + m["id"], "labelled": m["id"] in LABELLED, "points": pts, "info": info})

# =====================================================================================  3. widths (px)
# Measured from the live scene (1280x720 frame): B027-B030 boat arrows = shaft 6 px + 1.6 px highlight,
# head 16 x 13 px; B031 word-map rays = 2.6 px, head ~10.6 x 7 px.  Portrait 720x1280 keeps the same px
# (same short side); 1080x1920 = x1.5.  In 3D: w_px(z) = w_ref * z_ref / z, clamped to [1.5, 1.6*w_ref].
WIDTH = {"720p": {"ray": 2.6, "arrow": 6.0, "highlight": 1.6, "head_ray": [10.6, 7.0], "head_arrow": [16, 13]},
         "1080x1920": {"ray": 3.9, "arrow": 9.0, "highlight": 2.4, "head_ray": [15.9, 10.5], "head_arrow": [24, 19.5]},
         "floor_px": 1.5, "depth_rule": "w_px = w_ref * z_ref / z, clamp [1.5, 1.6*w_ref]"}
COL = {"ray": "rgb(96,78,45)", "ray_head": "rgb(88,68,36)", "arrow": "rgb(95,62,22)", "highlight": "rgb(166,126,76)",
       "unlabelled": "rgb(120,104,76)", "paper": "#CFCBBE"}

# =====================================================================================  4. outputs
D = HERE / "data"; D.mkdir(exist_ok=True)
def dump(p, obj): p.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")
dump(D / "boat_space.json", boat_space)
dump(D / "things_people_make.json", tpm)
dump(D / "inventions.json", inv)
dump(D / "world.json", world)
dump(D / "curves_space3d.json", {
    "_note": "TOOL-3DLINE prims (P032 schema §3): each curve is a `polyline` with literal 3D points, sampled from the "
             "equations in CURVES_nested-spaces.md; arrowheads = `arrow` prim on the last shaft segment. Prototype data.",
    "space": "boats-local", "widths": WIDTH, "colors": COL,
    "prims": [{"id": c["id"], "kind": "polyline", "points": [[rnd(x) for x in p] for p in c["points"]][::-1],
               "width": WIDTH["720p"]["ray"], "color": COL["ray"] if c["labelled"] else COL["unlabelled"],
               "widthByDepth": True, "tracks": {"draw": [[0, 0.88], [2.6, 1, "standard"]]}} for c in curves] +
             [{"id": c["id"] + "-head", "kind": "arrow", "from": [rnd(x) for x in c["points"][1]],
               "to": [rnd(x) for x in c["points"][0]], "width": WIDTH["720p"]["ray"],
               "head": {"shape": "triangle", "length": 10.6, "width": 7, "size": "screen"}} for c in curves]})

# ---- proof scene: static perspective camera, curves projected to the player's existing SVG `path` nodes.
W, H, F = 1280, 720, 900.0
EYE = v_add(v_add(v_mul(A, 3.4), v_mul(SIDE, 3.0)), v_mul(UPV, 1.5))
LOOK = v_mul(A, -2.6)
fwd = norm(v_sub(LOOK, EYE)); right = norm(cross(fwd, [0, 0, 1])); up = cross(right, fwd)
def proj(p):
    d = v_sub(p, EYE); z = dot(d, fwd)
    return (W / 2 + F * dot(d, right) / z, H / 2 - F * dot(d, up) / z, z)
Z_REF = length(v_sub([0, 0, 0], EYE))

def seg_paths(c, t0, t1, labelled):
    """split one curve into depth bands so stroke width follows w_ref*z_ref/z (SVG width is constant per path)."""
    pr = [proj(p) for p in c["points"]]
    pr = [q for q in pr if q[2] > 0.3]
    wref = WIDTH["720p"]["ray"] * (1.0 if labelled else 0.75)
    nodes, chunk, n = [], [], len(pr)
    bands = [(0, 7), (6, 18), (17, 30), (29, 42), (41, n)]
    for bi, (s, e) in enumerate(bands):
        seg = pr[s:e]
        if len(seg) < 2: continue
        zmid = seg[len(seg) // 2][2]
        w = max(1.5, min(1.6 * wref, wref * Z_REF / zmid))
        d = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y, _ in seg)
        # tails reveal outward from the boat, band after band, one continuous eased sweep
        a0 = t0 + (t1 - t0) * (s / n); a1 = t0 + (t1 - t0) * (min(e, n) / n)
        tr = {"draw": [[0, 1 if bi == 0 else 0]] if bi == 0 else [[a0, 0], [a1, 1, "linear"]]}
        nodes.append({"id": f"{c['id']}-b{bi}", "type": "path", "box": [0, 0, W, H],
                      "path": {"d": d, "strokes": [{"color": COL["ray"] if labelled else COL["unlabelled"],
                                                    "width": round(w, 2), "cap": "round"}]},
                      "tracks": tr, "why": f"depth band {bi}, width {w:.2f}px = w_ref*z_ref/z"})
    # arrowhead at the tip (triangle in screen space along the last shaft segment)
    (x0, y0, _), (x1, y1, _) = pr[1], pr[0]
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
    hl, hw = (10.6, 7.0) if labelled else (8.0, 5.2)
    bx, by = x1 - ux * hl, y1 - uy * hl
    d = f"M {x1:.2f} {y1:.2f} L {bx - uy*hw/2:.2f} {by + ux*hw/2:.2f} L {bx + uy*hw/2:.2f} {by - ux*hw/2:.2f} Z"
    nodes.append({"id": c["id"] + "-head", "type": "path", "box": [0, 0, W, H],
                  "path": {"d": d, "strokes": [{"color": COL["ray_head"], "width": 0.8}], "fill": {"color": COL["ray_head"]}}})
    return nodes, pr[0]

ASSET_REL = "../../../../pipeline/wt/system/scenes/assets/opening/muse/final/"
CHIP_W = {"canoe": 312, "galleon": 366, "yacht": 288, "houseboat": 498, "kayak": 303, "speedboat": 492}
children = [{"id": "paper", "type": "path", "box": [0, 0, W, H],
             "path": {"d": f"M 0 0 L {W} 0 L {W} {H} L 0 {H} Z", "strokes": [], "fill": {"color": COL["paper"]}}}]
chips, assets = [], {}
for c in curves:
    lab = c["labelled"]
    nodes, tip = seg_paths(c, 0.6, 3.6, lab)
    children += nodes
    if lab:
        nm = c["id"][4:]; h = 34; w = CHIP_W[nm] * h / 126
        assets["chip-" + nm] = {"src": ASSET_REL + f"chip-{nm}.webp"}
        chips.append({"id": "lab-" + nm, "type": "image", "asset": "chip-" + nm,
                      "box": [round(tip[0] - w / 2, 1), round(tip[1] - h - 8, 1), round(w, 1), h]})
# the merged single road (one thick line on the centre axis) appears where the lanes have converged
road_pts = [proj(v_mul(A, -(1.9 + H_RAMP + K * math.tan(math.pi / 2 * u)))) for u in [0.55 + 0.43 * i / 30 for i in range(31)]]
road_pts = [q for q in road_pts if q[2] > 0.3]
children.append({"id": "bundle-road", "type": "path", "box": [0, 0, W, H],
                 "path": {"d": "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y, _ in road_pts),
                          "strokes": [{"color": COL["arrow"], "width": 6, "cap": "round"},
                                      {"color": COL["highlight"], "width": 1.6, "cap": "round", "dy": -0.9}]},
                 "tracks": {"draw": [[2.6, 0], [3.8, 1, "standard"]]},
                 "why": "the bundle has thinned into one road (existing B027 arrow style: 6 px + 1.6 px highlight)"})
children += chips
scene = {"format": "muse-scene/2", "fps": 30, "size": [W, H], "duration": 4.0, "background": COL["paper"],
         "title": "P029 v3 proof — boat-space arrows pull back into an asymptotic highway (PROTOTYPE, fabricated data)",
         "assets": assets, "root": {"id": "film", "type": "group", "children": children}}
P = HERE / "proof"; P.mkdir(exist_ok=True)
dump(P / "proof_scene.json", scene)
print("members", len(members), "curves", len(curves), "cos(tpm,inventions)", inv["cos_things_people_make_vs_inventions"])
