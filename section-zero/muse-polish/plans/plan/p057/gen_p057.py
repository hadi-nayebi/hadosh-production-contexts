#!/usr/bin/env python3
"""P057 (J0079): three KEY FRAMES for B082a-d "steps in local maps" — PROTOTYPE / reference, fabricated seeded data.
Built for OUR player (space3d layer, muse-scene/2), 1280x720, existing arrow look (SPACE3D.md §6).
  kf1  B082a "...also takes brother to sister": people branch, three local maps, one amber step reused in parallel
  kf2  B082b "one boat to many boats": things-people-make map, green plural step (+ faint house->houses copy)
  kf3  B082c "each step is one direction, shared by many words": pull-back, a dozen local maps, steps parallel per colour
Every value is data; the player stays generic. Never shipped as-is (story-level timing comes from the takes)."""
import json, math, random, pathlib, sys
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE / 'system/scenes/proto'; AS = SC / 'assets'
W, H = 1280, 720
BG = '#bcaf9b'

# ---------- tiny vector kit ----------
def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, k): return [x * k for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)); return [x / l for x in a]
def rot(v, axis, deg):  # Rodrigues
    k = norm(axis); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return add(add(mul(v, c), mul(cross(k, v), s)), mul(k, dot(k, v) * (1 - c)))
def tangent_basis(n):
    n = norm(n); a = [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]
    e1 = norm(cross(a, n)); e2 = cross(n, e1); return e1, e2
def R3(v): return [round(x, 5) for x in v]

class Cam:  # mirror of player pinhole: lookat, up z, fovY 40
    def __init__(s, eye, target, fov=40):
        s.eye = eye; s.view = norm(sub(target, eye)); s.right = norm(cross(s.view, [0, 0, 1])); s.up = cross(s.right, s.view)
        s.f = (H / 2) / math.tan(math.radians(fov) / 2)
    def p(s, P):
        v = sub(P, s.eye); d = dot(v, s.view)
        return (W / 2 + s.f * dot(v, s.right) / d, H / 2 - s.f * dot(v, s.up) / d, d)

# ---------- branches (locked six, Hadi 00:33) ----------
BR = {'people': norm([0.30, -0.82, 0.48]), 'make': norm([-0.66, -0.70, 0.12]), 'do': norm([0.82, -0.42, -0.30]),
      'nature': norm([-0.35, 0.55, 0.75]), 'qualities': norm([0.45, 0.65, -0.55]), 'time': norm([-0.55, 0.35, -0.75])}
DOT = {'people': '#7d6446', 'make': '#6e5a38', 'do': '#5d6448', 'nature': '#66704c', 'qualities': '#7a6a58', 'time': '#6a6258'}
STEP = {'gender': '#803a18', 'plural': '#2e5a3a', 'past': '#2f4a6e'}   # amber (existing arrow-amber), pin green, ink blue

def styles():
    def arrow(col, halo):
        return {'strokes': [{'color': halo, 'width': 9, 'cap': 'round', 'opacity': .45, 'blur': 3},
                            {'color': col, 'width': 4.5, 'cap': 'butt'}],
                'head': {'shape': 'triangle', 'length': 17, 'width': 14, 'fill': col, 'stroke': {'color': col, 'width': 1}}}
    return {'step-gender': arrow(STEP['gender'], '#965a2d'), 'step-plural': arrow(STEP['plural'], '#5e8a64'),
            'step-past': arrow(STEP['past'], '#5f7aa0'),
            'axis': {'strokes': [{'color': '#585442', 'width': 1.6, 'cap': 'round', 'opacity': .7}]},
            'leader': {'strokes': [{'color': '#585442', 'width': 1.5, 'dash': '6 4'}]},
            'trail': {'strokes': [{'color': '#803a18', 'width': 2, 'dash': '5 6', 'opacity': .6}]}}

# ---------- assets ----------
def ink_tag(text, name):
    """category caption: plain dark ink, no plate (hierarchy: words = chips, categories = ink captions)"""
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf', 56)
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), text, font=f)
    im = Image.new('RGBA', (x1 - x0 + 24, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((12 - x0, 12 - y0 + 4), text, font=f, fill=(58, 42, 24, 255))
    im.save(AS / f'tag-{name}.webp', quality=92); return im.size

def chip_size(word):
    im = Image.open(AS / f'chip-{word.replace(" ", "-")}.webp'); return im.size

# ---------- local map ----------
def local_map(c, n, r, step_kind, svec, a_off, words=None, ghost=False, mid=''):
    """returns (points, prims, disc polygon). c = centre, n = outward normal, r = halo radius,
    svec = the step vector (world), a_off = start word offset from c."""
    e1, e2 = tangent_basis(n)
    a = add(add(c, a_off), mul(n, 0.012)); b = add(a, svec); c = add(c, mul(n, 0.004)); cd = add(c, mul(n, -0.03))
    pts = {f'{mid}-a': R3(a), f'{mid}-b': R3(b), f'{mid}-c': R3(c)}
    disc = [R3(add(cd, add(mul(e1, r * math.cos(t)), mul(e2, r * 0.82 * math.sin(t))))) for t in [2 * math.pi * i / 40 for i in range(40)]]
    prims = [{'id': f'{mid}-frame', 'kind': 'frame', 'at': f'{mid}-c', 'axes': [R3(e1), R3(e2), R3(n)], 'length': r * 0.42,
              'style': 'axis', 'opacity': 0.35 if ghost else 0.55, 'widthMode': 'depth', 'kMin': .5, 'kMax': 1.6},
             {'id': f'{mid}-dots', 'kind': 'dots', 'names': [f'{mid}-a', f'{mid}-b'], 'dotPx': 4.2, 'fill': '#3a2a18',
              'opacity': 0.6 if ghost else 1, 'widthMode': 'depth', 'kMin': .5, 'kMax': 1.8},
             {'id': f'{mid}-step', 'kind': 'arrow', 'from': f'{mid}-a', 'to': f'{mid}-b', 'style': f'step-{step_kind}',
              'opacity': 0.7 if ghost else 1, 'widthMode': 'depth', 'kMin': .35, 'kMax': 1.7}]
    return pts, prims, disc

def sphere_prim(rng_seed=57, scale=1.0):
    fams = []
    for i, (k, v) in enumerate(BR.items()):
        fams.append({'count': 120, 'seed': 100 + i, 'color': DOT[k], 'around': R3(v)})
    fams.append({'count': 260, 'seed': 99, 'color': '#8a7a62'})
    return {'id': 'ball', 'kind': 'sphereDots', 'center': [0, 0, 0], 'radius': 1, 'families': fams, 'spread': 0.62,
            'dotPx': 2.4 * scale, 'opacity': 0.85}

def label_nodes(cam, ptsw, items, space, kf):
    """items: (point name, asset, side px vector, height). Plaque on a dashed leader from the dot; offsets solved
    in the generator's projection mirror so plaques sit beside, never on, the arrows."""
    nodes, prims = [], []
    for pn, asset, (ox, oy), h, op in items:
        w0, h0 = Image.open(AS / f'{asset}.webp').size; w = w0 * h / h0
        nid = f'{kf}-lab-{asset}'
        nodes.append({'id': nid, 'type': 'image', 'asset': asset, 'box': [0, 0, round(w, 1), h], 'origin': [0.5, 0.5],
                      'anchor': {'space': space, 'point': pn, 'offset': [ox, oy]}, 'opacity': op,
                      'why': 'word plaque on a dashed leader beside its dot (P035 critique: labels must attach to tips)'})
        if asset.startswith('chip'):
            prims.append({'id': f'{nid}-ld', 'kind': 'leader', 'from': pn, 'to': {'node': nid, 'attach': [0.5 - 0.5 * math.copysign(1, ox) * (abs(ox) > abs(oy)), 0.5 - 0.5 * math.copysign(1, oy) * (abs(oy) >= abs(ox))]},
                          'style': 'leader', 'opacity': op})
    return nodes, prims

def scene(kf, cam_eye, cam_tgt, prims, points, discs, label_items, extra_nodes=(), fov=40, roll=0):
    space = 'w'
    cam = Cam(cam_eye, cam_tgt, fov)
    poly = {'format': 'muse-polylines/1', 'sets': {'halos': []}, 'fills': {'halos': {k: v for k, v in discs.items()}}}
    (SC / f'p057_{kf}_halos.json').write_text(json.dumps(poly))
    halo = {'id': 'halos', 'kind': 'polylineSet', 'asset': 'halos', 'set': 'halos',
            'fills': {k: {'color': '#ece2cc', 'glow': 22, 'opacity': op} for k, op in
                      ((k, (0.42 if k.endswith('g') else 0.7)) for k in discs)}}
    lnodes, lprims = label_nodes(cam, points, label_items, space, kf)
    assets = {'halos': {'src': f'p057_{kf}_halos.json'}}
    for it in label_items: assets[it[1]] = {'src': f'assets/{it[1]}.webp'}
    for n in extra_nodes: assets[n['asset']] = {'src': f'assets/{n["asset"]}.webp'}
    sc = {'format': 'muse-scene/2', 'fps': 24, 'size': [W, H], 'duration': 1.0, 'background': BG,
          'title': f'P057 {kf} — PROTOTYPE key frame, fabricated seeded data (not a final asset)',
          'styles': styles(), 'assets': assets,
          'spaces': {space: {'camera': {'mode': 'lookat', 'fovY': fov, 'tracks': {'eye': R3(cam_eye), 'target': R3(cam_tgt), 'roll': roll}},
                             'points': points}},
          'root': {'id': 'film', 'type': 'group', 'children': [
              {'id': 'world', 'type': 'space3d', 'space': space, 'box': [0, 0, W, H], 'prims': [halo] + prims + lprims}] + lnodes + list(extra_nodes)}}
    (SC / f'p057_{kf}.json').write_text(json.dumps(sc, indent=1))
    return cam

def tag_node(name, space, point, off, h=40, op=0.9):
    w0, h0 = Image.open(AS / f'tag-{name}.webp').size
    return {'id': f'tag-{name}-{point}', 'type': 'image', 'asset': f'tag-{name}', 'box': [0, 0, round(w0 * h / h0, 1), h],
            'origin': [0.5, 0.5], 'anchor': {'space': space, 'point': point, 'offset': off}, 'opacity': op,
            'why': 'category caption in ink, no plate: says which local map we are in'}

def jitter(v, rng, deg):
    ax = norm([rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)]); return rot(v, ax, rng.uniform(-deg, deg))

# ======================================================================================================
ROLL1=float(__import__('os').environ.get('ROLL1','0'))
LAB1=[('pm0-a','chip-man',(-80,50),54,0.8),('pm0-b','chip-woman',(90,-50),54,0.8),('pm1-a','chip-brother',(-90,48),58,1),('pm1-b','chip-sister',(86,-46),58,1),('pm2-a','chip-king',(-66,40),44,0.7),('pm2-b','chip-queen',(70,-38),44,0.7)]
LAB2=[('mk0-a','chip-boat',(-86,52),62,1),('mk0-b','chip-boats',(90,-50),62,1),('mk1-a','chip-house',(-66,38),42,0.65),('mk1-b','chip-houses',(70,-36),42,0.65)]
def build():
    for t, n in (('people', 'people'), ('things people make', 'things-people-make'), ('things people do', 'things-people-do')):
        ink_tag(t, n)
    rng = random.Random(57)
    P, M, D = BR['people'], BR['make'], BR['do']
    # step vectors: one world vector per step kind (honest: copies jittered <=5 deg, "also takes", never "exactly")
    pe1, pe2 = tangent_basis(P); me1, me2 = tangent_basis(M); de1, de2 = tangent_basis(D)
    sG = mul(norm(add(pe1, mul(pe2, 0.25))), 0.15)
    sP = mul(norm(add(me2, mul(me1, -0.3))), 0.15)
    sT = mul(norm(add(de1, mul(de2, 0.5))), 0.15)

    # ---------------- KF1: people branch, three local maps along the arm ----------------
    pts, prims, discs = {}, [sphere_prim()], {}
    arm = norm(add(pe2, mul(pe1, -0.35)))
    cs = [mul(norm(add(P, mul(arm, -0.30 + 0.30 * k))), 1.06) for k in range(3)]
    pairs = [('man', 'woman'), ('brother', 'sister'), ('king', 'queen')]
    for k, c in enumerate(cs):
        sv = jitter(sG, rng, 4) if k else sG
        p2, pr, disc = local_map(c, norm(c), 0.135, 'gender', sv, add(mul(sv, -0.5), mul(arm, 0.035)), ghost=(k == 2), mid=f'pm{k}')
        if k == 2:  # king/queen map only opening: step not drawn yet (it lands on "even king to queen")
            pr = [x for x in pr if not x['id'].endswith('-step')]
        pts.update(p2); prims += pr; discs[f'pm{k}' + ('g' if k == 2 else '')] = disc
    pts['tag-people'] = R3(mul(add(cs[2], mul(arm, 0.17)), 1.05))
    n1 = norm(cs[1]); a1 = norm(sub(cs[2], cs[0])); side = norm(cross(n1, a1))
    eye = add(cs[1], add(mul(n1, float(__import__('os').environ.get('EN','0.75'))), add(mul(side, -0.85), mul(a1, -0.55)))); tgt = add(cs[1], add(mul(a1, 0.03), mul(side, 0.03)))
    ROLL = ROLL1
    cam = Cam(eye, tgt)
    labs = LAB1
    scene('kf1', eye, tgt, prims, pts, discs, labs, roll=ROLL, extra_nodes= [tag_node('people', 'w', 'tag-people', [0, 0], 46, 0.95)])
    rep = {'kf1': {k: [round(x) for x in cam.p(pts[k])[:2]] for k in ('pm0-a', 'pm0-b', 'pm1-a', 'pm1-b', 'pm2-a', 'pm2-b','tag-people')}}

    # ---------------- KF2: things people make, boat -> boats ----------------
    pts, prims, discs = {}, [sphere_prim()], {}
    marm = norm(add(me2, mul(me1, 0.6)))
    cB = mul(M, 1.06); cH = mul(norm(add(M, mul(marm, 0.32))), 1.06)
    p2, pr, d1 = local_map(cB, norm(cB), 0.14, 'plural', sP, add(mul(sP, -0.5), mul(marm, -0.02)), mid='mk0'); pts.update(p2); prims += pr; discs['mk0'] = d1
    p2, pr, d2 = local_map(cH, norm(cH), 0.12, 'plural', jitter(sP, rng, 4), mul(sP, -0.5), ghost=True, mid='mk1'); pts.update(p2); prims += pr; discs['mk1g'] = d2
    # far away on the ball: the people map's amber step is still there (continuity: we travelled)
    cPf = mul(norm(add(P, mul(arm, -0.3))), 1.06)
    p2, pr, d3 = local_map(cPf, norm(cPf), 0.12, 'gender', sG, mul(sG, -0.5), ghost=True, mid='pf'); pts.update(p2); prims += pr; discs['pfg'] = d3
    pts['tag-make'] = R3(mul(add(cB, mul(marm, -0.17)), 1.05))
    cm = mul(add(cB, cH), 0.5); n2 = norm(cm); a2 = norm(sub(cH, cB)); side2 = norm(cross(n2, a2))
    eye = add(cm, add(mul(n2, 0.42), add(mul(side2, -0.45), mul(a2, -0.42)))); tgt = add(cm, mul(a2, -0.1))
    cam = Cam(eye, tgt)
    labs = LAB2
    scene('kf2', eye, tgt, prims, pts, discs, labs, [tag_node('things-people-make', 'w', 'tag-make', [0, 0], 46, 0.95)])
    rep['kf2'] = {k: [round(x) for x in cam.p(pts[k])[:2]] for k in ('mk0-a', 'mk0-b', 'mk1-a', 'mk1-b', 'pf-a','tag-make')}

    # ---------------- KF3: pull back — a dozen local maps, one direction per step kind ----------------
    pts, prims, discs = {}, [sphere_prim(scale=1.0)], {}
    groups = [('people', P, sG, 'gender'), ('make', M, sP, 'plural'), ('do', D, sT, 'past')]
    for gi, (gname, cdir, sv0, kind) in enumerate(groups):
        e1, e2 = tangent_basis(cdir)
        for j in range(4):
            ang = 2 * math.pi * j / 4 + gi
            c = mul(norm(add(cdir, add(mul(e1, 0.30 * math.cos(ang)), mul(e2, 0.30 * math.sin(ang))))), 1.05)
            p2, pr, dd = local_map(c, norm(c), 0.10, kind, mul(jitter(sv0, rng, 4), 1.0), mul(sv0, -0.5), mid=f'g{gi}{j}')
            pts.update(p2); prims += pr; discs[f'g{gi}{j}'] = dd
        pts[f'tag-{gname}'] = R3(mul(cdir, 1.48))
    eye = [0.15, -3.55, 0.55]; tgt = [0.05, 0, -0.02]
    cam = Cam(eye, tgt)
    tags = [tag_node('people', 'w', 'tag-people', [0, 0], 42), tag_node('things-people-make', 'w', 'tag-make', [-70, 0], 42),
            tag_node('things-people-do', 'w', 'tag-do', [0, 0], 42)]
    scene('kf3', eye, tgt, prims, pts, discs, [], tags)
    rep['kf3'] = {k: [round(x) for x in cam.p(pts[k])[:2]] for k in pts if k.startswith('tag-')}
    print(json.dumps(rep))

if __name__ == '__main__':
    build()
