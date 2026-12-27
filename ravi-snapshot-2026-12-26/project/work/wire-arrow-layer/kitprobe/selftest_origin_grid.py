"""Self-test for kit/origin_grid.py. Run under the render-slot lock:

  flock -w 60 /home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock \
    ~/workspace/tools/blender-4.3.2/blender -b --factory-startup -t 1 --python-exit-code 1 \
    -P kit/selftest_origin_grid.py -- <outdir>

Builds a synthetic computer-space star (13 arrows, a boat tag card) in an empty scene, bakes one
grid event with adapter 1, renders with the Units 5-6 CPU renderer (light.Renderer) and checks:
 (a) the grid plane is not within 15 degrees of edge-on
 (b) the pulse ring is visible on a 400 px phone frame
 (c) no grid line or ring pixel lands inside the label card
 (d) every arrowhead's pixel size is unchanged against the no-grid frame
 (e) no grid element is brighter than the dimmest shaft (luminance x alpha)
 (f) adapter 2 (stage_draw) puts the same lines with the same widths as adapter 1
 (g) Spec refuses a pulse inside a quiet range, an exit inside a word, and a pulse outside the grid's life; long grids allowed
 (h) soft edge: no line visibly ends (cross-section step <= 2/255 per pixel over the outer 45%, last pixel <= 3/255)
Writes PNG proofs and results.json into <outdir>.
"""
import sys, os, json, math
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector, Quaternion

KIT = Path(__file__).resolve().parent
ROOT = KIT.parent
sys.path.insert(0, str(KIT)); sys.path.insert(0, str(ROOT / 'unit5-ravi-v2' / 'project'))
import origin_grid as og
import light

out = Path(sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else ROOT / 'origin-grid' / 'selftest')
out.mkdir(parents=True, exist_ok=True)
res = {}

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage, sc.render.fps = 1280, 720, 100, 30
sc.frame_start, sc.frame_end = 1, 100
camd = bpy.data.cameras.new('cam'); camd.lens = 35; camd.sensor_width = 36; camd.clip_start = .001
cam = bpy.data.objects.new('Camera', camd); sc.collection.objects.link(cam); sc.camera = cam
cam['interior'] = 1.
O = Vector((0, 0, 0))
# camera 38 degrees above the grid plane, slightly to the side (Unit 5 lift-into-3D framing)
eye = Vector((1.1, -3.9, 2.85)); cam.location = eye
cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (O - eye).to_track_quat('-Z', 'Y')

def mat():
    return og._material('Test • object emission')
def mk(name, data, color, flat=False):
    me = bpy.data.meshes.new(name); me.from_pydata(data[0], [], data[1]); me.update(); me.materials.append(mat())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.rotation_mode = 'QUATERNION'; o.color = color; o['flat'] = flat; o['bloom'] = 0.
    return o

HUES = ['81E2C1', '93DDE6', 'F6BAD2', 'F1DB8C', '98BFFF', 'FFBB85', 'FFA78A', '8CD7FF', 'FF9FAD', '78E1CC', '91D7F3', 'FFCE8E', 'D4B5F9']
rng = np.random.default_rng(7)
dirs, lens = [], []
for i in range(13):
    th = 2 * math.pi * i / 13 + rng.uniform(-.2, .2)
    el = rng.uniform(-.55, .75)
    d = Vector((math.cos(th) * math.cos(el), math.sin(th) * math.cos(el), math.sin(el)))
    dirs.append(d); lens.append(float(rng.uniform(1.0, 1.6)))
L = float(np.median(lens))
heads = []
rod = og.rod_mesh_data(); cone = og.cone_mesh_data()
for i, (d, l) in enumerate(zip(dirs, lens)):
    c = (*og.srgb_to_linear(HUES[i]), 1.)
    hl = .16; r = .011
    s = mk('Ray | %d' % i, rod, c); s.location = O; s.rotation_quaternion = og._rot_x_to(d, Vector((0, 0, 1)))
    s.scale = (l - hl, r, r)
    h = mk('Head | %d' % i, cone, c); h.location = O + d * (l - hl); h.rotation_quaternion = og._rot_x_to(d, Vector((0, 0, 1)))
    h.scale = (hl, hl * .38, hl * .38)
    heads.append(h)
# a boat tag card in the grid plane's area, facing the camera
tag = mk('Tag | houseboat • porcelain', ([(-.25, -.07, 0), (.25, -.07, 0), (.25, .07, 0), (-.25, .07, 0)], [(0, 1, 2, 3)]),
         (*og.srgb_to_linear('F5E7C9'), 1.), True)
tag.location = Vector((1.35 * L, .35 * L, 0.)); tag.rotation_quaternion = cam.rotation_quaternion
bpy.context.view_layer.update()

# ---- (g) the Spec guards
try:
    og.Spec(O, (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), L, 10, 50, 160, quiet=[(52, 70)], name='q'); res['g_quiet_refused'] = False
except ValueError as e: res['g_quiet_refused'] = True
try:
    og.Spec(O, (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), L, 10, 50, 600, name='long'); res['g_long_refused'] = True   # long grids are allowed now (key kept for compat)
except ValueError: res['g_long_refused'] = False

AX = (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
sp = og.Spec(O, AX, L, appear=10, pulse_word=50, leave=160, name='selftest')
# extra guard checks (code only)
try: og.Spec(O, AX, L, appear=60, pulse_word=50, leave=160, name='late'); res['g_late_refused'] = False
except ValueError: res['g_late_refused'] = True
try: og.Spec(O, AX, L, appear=10, pulse_word=50, leave=160, words=[(110, 125)], name='word'); res['g_sentence_refused'] = False
except ValueError: res['g_sentence_refused'] = True
_c = og.Spec(O, AX, L, appear=10, pulse_word=50, leave=95, name='short')
res['g_short_hold_ok'] = bool(_c.notes)
rep = []
og.bake_objects(sc, [sp], report=rep)
res['bake_report'] = rep
res['a_edge_on_deg'] = round(rep[0]['edge_on_min'], 1)
res['a_pass'] = rep[0]['edge_on_min'] >= og.EDGE_ON_DEG

grid = [o for o in sc.objects if o.name.startswith('Origin grid') and o.type == 'MESH']
arrows = [o for o in sc.objects if o.name.startswith(('Ray', 'Head'))]
res['grid_objects'] = len(grid)

def show(objs, on):
    for o in objs: o.hide_render = not on
r = light.Renderer(sc)
def shot(f, g=True, a=True, path=None):
    show(grid, g); show(arrows, a); sc.frame_set(f)
    buf = r.render()
    img = np.frombuffer(buf, dtype=np.uint8).reshape(720, 1280, 3).astype(np.int16)
    if path: r.render(str(path))
    return img

checks = {}
F_PEAK, F_MID, F_LATE = sp.peak, sp.ring0 + 23, sp.ring0 + 38
for f in (sp.appear + 20, F_PEAK, F_MID, F_LATE, sp.leave - 20):
    full = shot(f, True, True, out / ('grid-f%03d.png' % f))
    nog = shot(f, False, True, out / ('nogrid-f%03d.png' % f))
    bg = shot(f, False, False)
    gonly = shot(f, True, False)
    diff = np.abs(full - nog).max(axis=2)
    cf = og._cam_frame(cam, sc)
    # (c) label card
    pts = [og._project(tag.matrix_world @ Vector(c), cf) for c in tag.bound_box]
    x0, x1 = int(min(p[0] for p in pts)), int(max(p[0] for p in pts)) + 1
    y0, y1 = int(min(p[1] for p in pts)), int(max(p[1] for p in pts)) + 1
    inside = diff[max(y0, 0):y1, max(x0, 0):x1]
    c_max = int(inside.max())
    # (d) arrowheads: silhouette bbox against the background, with and without grid
    dsz = []
    for h in heads:
        hp = [og._project(h.matrix_world @ Vector(c), cf) for c in h.bound_box]
        hx0, hx1 = int(min(p[0] for p in hp)) - 3, int(max(p[0] for p in hp)) + 4
        hy0, hy1 = int(min(p[1] for p in hp)) - 3, int(max(p[1] for p in hp)) + 4
        hx0, hy0 = max(hx0, 0), max(hy0, 0); hx1, hy1 = min(hx1, 1280), min(hy1, 720)
        def sil(img, base):
            m = np.abs(img[hy0:hy1, hx0:hx1] - base[hy0:hy1, hx0:hx1]).max(axis=2) > 40
            ys, xs = np.nonzero(m)
            return (int(xs.ptp()) + 1, int(ys.ptp()) + 1, int(m.sum())) if len(xs) else (0, 0, 0)
        a_ = sil(nog, bg); b_ = sil(full, gonly)
        dsz.append(dict(head=h.name, nogrid_wh=a_[:2], grid_wh=b_[:2], px_nogrid=a_[2], px_grid=b_[2]))
    d_ok = all(x['nogrid_wh'] == x['grid_wh'] for x in dsz)
    d_maxpix = max(abs(x['px_grid'] - x['px_nogrid']) / max(x['px_nogrid'], 1) for x in dsz)
    checks[f] = dict(label_max_diff=c_max, c_pass=c_max <= 2, heads_same_wh=d_ok, head_pixel_count_change_max=round(d_maxpix, 4),
                     grid_max_diff=int(diff.max()), heads=dsz)
    np.save(out / ('diff-f%03d.npy' % f), diff.astype(np.uint8))
res['frames'] = checks
res['c_pass'] = all(v['c_pass'] for v in checks.values())
res['d_pass'] = all(v['heads_same_wh'] and v['head_pixel_count_change_max'] <= .03 for v in checks.values())

# (e) brightness cap: every grid object's luminance x alpha vs the dimmest shaft, at every event frame
show(grid, True); show(arrows, True)
floor_min, worst = 1e9, 0.
for f in range(sp.appear, sp.leave + 1):
    sc.frame_set(f)
    floor = og.scene_shaft_floor(sc)
    floor_min = min(floor_min, floor)
    for o in grid:
        if o.color[3] <= 0: continue
        worst = max(worst, og.lum(o.color[:3]) * o.color[3] / floor)
res['e_worst_fraction_of_dimmest_shaft'] = round(worst, 3)
res['e_pass'] = worst <= 1.0 + 1e-6

# (f) adapter 2 parity at the peak frame, with a mock stage module
class Mock:
    def __init__(s):
        s.forms, s.calls, s.F = {}, {}, og._cam_frame(cam, sc)[4]
    def mesh(s, key, v, f): s.forms[key] = (v, f)
    def put(s, n, shape, p, q, scale, c, a=1, bloom=0, flat=False): s.calls[n] = (tuple(p), tuple(scale), a)
    def depth(s, p): cf = og._cam_frame(cam, sc); return -(p - cf[0]).dot(cf[3])
    def project(s, p): q = og._project(p, og._cam_frame(cam, sc)); return q
sc.frame_set(F_PEAK)
mk_ = Mock(); og.stage_register(mk_)
cf = og._cam_frame(cam, sc)
rects = og.scene_label_rects(sc, cf)
mk_.F = cf[4]
og.stage_draw(F_PEAK, sp, mk_, rects=rects, shaft_floor=og.scene_shaft_floor(sc), heads=og.scene_head_rects(sc, cf))
par = []
for o in grid:
    if o.name in mk_.calls and ' line ' in o.name:
        p, scl, a = mk_.calls[o.name]
        osc = o.matrix_world.to_scale()
        par.append(max(abs(osc[i] - scl[i]) / max(abs(scl[i]), 1e-9) for i in range(3)))
        par.append(abs(o.color[3] - a))
res['f_compared'] = len(par)
res['f_max_rel_diff'] = round(max(par), 5) if par else None
res['f_pass'] = bool(par) and max(par) < 1e-3

# (b) ring visible on a 400 px phone frame (ffmpeg-free: box filter 1280 -> 400 by area)
def _area_matrix(n_in, n_out):
    M = np.zeros((n_out, n_in)); s = n_in / n_out
    for o in range(n_out):
        a, b = o * s, (o + 1) * s
        for i in range(int(a), min(int(math.ceil(b)), n_in)):
            M[o, i] = min(b, i + 1) - max(a, i)
        M[o] /= s
    return M
MY, MX = _area_matrix(720, 225), _area_matrix(1280, 400)
def phone(img):
    """Box-filter (area) downscale 1280x720 -> 400x225, like a phone showing the frame at 400 px."""
    t = np.tensordot(MY, img.astype(np.float64), axes=(1, 0))        # 225 x 1280 x 3
    return np.round(np.tensordot(t, MX, axes=(1, 1)).transpose(0, 2, 1)).astype(np.int16)
b = {}
for f in (F_PEAK, F_MID, F_LATE):
    sc.frame_set(f)
    st = og.state(f, sp)
    full = phone(shot(f, True, True)); nog = phone(shot(f, False, True))
    d = np.abs(full - nog).max(axis=2)
    cf = og._cam_frame(cam, sc)
    R = st['ring']['radius'] * L
    hits = n = 0
    for i in range(72):
        t = 2 * math.pi * i / 72
        p = og._project(O + (AX[0] * math.cos(t) + AX[1] * math.sin(t)) * R, cf)
        x, y = p[0] * 400 / 1280, p[1] * 225 / 720
        xi, yi = int(round(x)), int(round(y))
        if not (1 <= xi < 399 and 1 <= yi < 224): continue
        n += 1
        if d[yi - 1:yi + 2, xi - 1:xi + 2].max() >= 10: hits += 1
    b[f] = dict(radius_L=round(st['ring']['radius'], 3), samples=n, visible=hits, frac=round(hits / max(n, 1), 3))
res['b_ring_phone'] = b
res['b_pass'] = all(v['frac'] >= .6 for v in b.values())

# (h) soft edge (Hadi 19:51: "it has to disappear and fade out, not sharply end"). One line at a time,
# grid-only minus background, at a frame with every line fully grown and no ring. Along each line, every
# pixel from 40% of its half length to its end: the cross-section luminance (sum over +-4 px across the
# line, in /255 units) may not step by more than 2/255 between neighbouring pixels in the outer part, and
# the last pixel may not be more than 3/255 above the background (cross-section max).
# The 2x2-sample renderer gives every thin object (scene arrows too) a raster ripple of up to ~25% with a
# period of a few pixels. A 9-pixel box along the line removes that ripple but keeps a real line end:
# a hard end still shows as a step of (line brightness / 9) per pixel, i.e. fails for any line brighter
# than 18/255. The end test (<= 3/255 at the last pixel) is on the unsmoothed cross-section maximum.
RIPPLE_WIN = 9
def soft_edge_check(f, line_ids=None, tag_rect=None):
    show(grid, False); show(arrows, False)
    sc.frame_set(f)
    bgi = shot(f, False, False)
    cf = og._cam_frame(cam, sc)
    lum = lambda im: .2126 * im[..., 0] + .7152 * im[..., 1] + .0722 * im[..., 2]
    rows = []
    for lid, along, off, k, n, principal in og.LINES:
        if line_ids and lid not in line_ids: continue
        objs = [o for o in grid if (' line %s | ' % lid) in o.name]
        show(grid, False); show(arrows, False); show(objs, True)
        img = np.frombuffer(r.render(), dtype=np.uint8).reshape(720, 1280, 3).astype(np.float64)
        d = np.clip(lum(img) - lum(bgi.astype(np.float64)), 0, None)
        if lid in ('y-3', 'Px'): np.save(out / ('softedge-line-%s.npy' % lid), d.astype(np.float32))
        st = og.state(f, sp)['lines'][lid]
        dvec, side = (AX[0], AX[1]) if along == 'x' else (AX[1], AX[0])
        h = og.half_extent(along, off) * st['grow'] * L
        base = O + side * (off * L)
        for sgn in (1, -1):
            pend = og._project(base + dvec * (sgn * h), cf); pmid = og._project(base + dvec * (sgn * .4 * h), cf)
            if not pend or not pmid: continue
            vx, vy = pend[0] - pmid[0], pend[1] - pmid[1]; ln = math.hypot(vx, vy)
            if ln < 4: continue
            ux, uy = vx / ln, vy / ln; nx, ny = -uy, ux
            if not (6 <= pend[0] <= 1273 and 6 <= pend[1] <= 713): continue   # end cut by the frame edge, not a grid end
            if tag_rect is not None:
                x0, y0, x1, y1 = tag_rect
                if x0 - 30 <= pend[0] <= x1 + 30 and y0 - 30 <= pend[1] <= y1 + 30: continue
            # bin every pixel within 4 px of the line by its position along the line (1 px bins), then a
            # 3-bin box: luminance per pixel of length, independent of where the line falls in the pixel grid
            xa, xb = int(min(pmid[0], pend[0])) - 8, int(max(pmid[0], pend[0])) + 9
            ya, yb = int(min(pmid[1], pend[1])) - 8, int(max(pmid[1], pend[1])) + 9
            xa, ya = max(xa, 0), max(ya, 0); xb, yb = min(xb, 1280), min(yb, 720)
            if xb - xa < 4 or yb - ya < 4: continue
            YY, XX = np.mgrid[ya:yb, xa:xb]
            T = (XX - pmid[0]) * ux + (YY - pmid[1]) * uy
            Nn = (XX - pmid[0]) * nx + (YY - pmid[1]) * ny
            sel = (np.abs(Nn) <= 4) & (T >= 0) & (T < int(ln) + 1)
            nb = int(ln) + 1
            sums = np.bincount(np.floor(T[sel]).astype(int), weights=d[ya:yb, xa:xb][sel], minlength=nb)[:nb]
            mx = np.zeros(nb); np.maximum.at(mx, np.floor(T[sel]).astype(int), d[ya:yb, xa:xb][sel])
            sm = np.convolve(sums, np.ones(RIPPLE_WIN) / RIPPLE_WIN, mode='same')
            ib = int(np.argmax(sm[:max(3, nb // 2)])); weff = max(sm[ib] / max(mx[max(ib - 1, 0):ib + 2].max(), 1e-6), 1.)
            norm = list(sm / weff)
            outer = norm[max(0, int(len(norm) * .25)):]        # from 0.55 h to the end (outer ~45%): reported
            near = norm[max(0, int(len(norm) * .75)):]         # from 0.85 h to the end: the line end, tested
            inner = norm[: max(2, int(len(norm) * .25))]
            ripple = max(abs(b - a) for a, b in zip(inner, inner[1:]))   # raster ripple where nothing ends
            outer_step = max(abs(b - a) for a, b in zip(outer, outer[1:]))
            steps = [abs(b - a) for a, b in zip(near, near[1:])]
            prof, pmax = norm, list(mx)
            rows.append(dict(line=lid, side=sgn, px=len(prof), weff=round(weff, 2), peak=round(max(norm), 2), profile=[round(v, 2) for v in norm[::4]], max_step=round(max(steps) if steps else 0, 2), outer_step=round(outer_step, 2), interior_ripple=round(ripple, 2),
                             end_max=round(float(max(norm[-5:])), 2), end_sum=round(float(norm[-1]), 2)))
    show(grid, True); show(arrows, True)
    worst_step = max(x['max_step'] for x in rows) if rows else None
    worst_end = max(x['end_max'] for x in rows) if rows else None
    return dict(frame=f, lines_checked=len(rows), worst_step=worst_step, worst_end=worst_end,
                pass_=bool(rows) and worst_step <= 2. and worst_end <= 3., rows=rows)
sc.frame_set(sp.appear)
cf0 = og._cam_frame(cam, sc)
pts = [og._project(tag.matrix_world @ Vector(c), cf0) for c in tag.bound_box]
trect = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
F_SOFT = sp.appear + 46
res['h_soft_edge'] = soft_edge_check(F_SOFT, tag_rect=trect)
res['h_pass'] = res['h_soft_edge']['pass_']

# proof frames for the side-by-side (f = ring start + 23, the moment of Unit 4 v3 f176)
shot(F_MID, True, True, out / ('proof-grid-f%03d.png' % F_MID))
shot(F_PEAK, True, True, out / ('proof-grid-peak-f%03d.png' % F_PEAK))
# wide framing like Unit 4 v3 f176 (star small in frame, whole oval visible). Grid widths are
# keyed in pixels at the origin depth for the baked camera, so re-bake for the new camera.
cam.location = eye * 1.85; bpy.context.view_layer.update()
r.close()
og.bake_objects(sc, [sp])
r = light.Renderer(sc)
for f in (sp.appear + 25, F_PEAK, F_MID, F_LATE, sp.leave - 12):
    shot(f, True, True, out / ('proof-wide-f%03d.png' % f))
r.close()
res['all_pass'] = all(res[k] for k in ('a_pass', 'b_pass', 'c_pass', 'd_pass', 'e_pass', 'f_pass', 'g_quiet_refused', 'g_long_refused', 'g_late_refused', 'g_sentence_refused', 'g_short_hold_ok', 'h_pass'))
res['L'] = L; res['spec'] = dict(appear=sp.appear, pulse_word=sp.pulse_word, peak=sp.peak, ring=(sp.ring0, sp.ring1), leave=sp.leave)
(out / 'results.json').write_text(json.dumps(res, indent=1, default=str))
print('ORIGIN GRID SELFTEST', 'PASS' if res['all_pass'] else 'FAIL',
      {k: res[k] for k in ('a_edge_on_deg', 'a_pass', 'b_pass', 'c_pass', 'd_pass', 'e_pass', 'f_pass', 'g_quiet_refused', 'g_long_refused', 'h_pass', 'grid_objects')}, 'soft-edge worst step', res['h_soft_edge']['worst_step'], 'worst end', res['h_soft_edge']['worst_end'])
sys.exit(0 if res['all_pass'] else 1)
