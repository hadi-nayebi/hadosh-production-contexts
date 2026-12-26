"""Shared helpers for the Unit 5 / Unit 6 origin-grid bakes (prep and real).

Everything the bake leaves in the .blend is ordinary objects + linear keys (kit adapter 1); nothing in
this module is needed at render time.
"""
import sys, json, math, hashlib
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector

ROOT = Path('/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0, str(ROOT / 'kit')); sys.path.insert(0, str(ROOT / 'unit5-ravi-v2' / 'project'))
import origin_grid as og
import light

RIPPLE_WIN = 9   # same rule as kit selftest (h)

def key_signature(prefix='Origin grid'):
    """{(action, data_path, index): sha1 of key times} for every pre-existing fcurve."""
    sig = {}
    for act in bpy.data.actions:
        if act.name.startswith(prefix): continue
        for fc in act.fcurves:
            t = np.empty(len(fc.keyframe_points) * 2, dtype='f4'); fc.keyframe_points.foreach_get('co', t)
            sig[(act.name, fc.data_path, fc.array_index)] = hashlib.sha1(t[0::2].tobytes()).hexdigest()
    return sig

def counts(prefix='Origin grid'):
    objs = [o for o in bpy.data.objects]
    grid = [o for o in objs if o.name.startswith(prefix)]
    fcs = sum(len(a.fcurves) for a in bpy.data.actions)
    gfcs = sum(len(a.fcurves) for a in bpy.data.actions if a.name.startswith(prefix))
    return dict(objects=len(objs), grid_objects=len(grid), fcurves=fcs, grid_fcurves=gfcs,
                drivers=sum(len(o.animation_data.drivers) for o in objs if o.animation_data),
                handlers=len(bpy.app.handlers.frame_change_pre) + len(bpy.app.handlers.frame_change_post) + len(bpy.app.handlers.render_pre))

def onscreen_floor(scene, patterns=('Shaft |', 'Arc |'), default=.25):
    """Luminance x alpha of the dimmest arrow shaft that is actually ON SCREEN at the current frame."""
    cf = og._cam_frame(scene.camera, scene)
    vals = []
    for o in scene.objects:
        if o.name.startswith('Origin grid') or o.type != 'MESH': continue
        if not any(o.name.startswith(p) for p in patterns) or 'edge' in o.name: continue  # 'Mean • shaft edge' is a dark outline, not a shaft
        if o.hide_render or o.color[3] < .05 or o.matrix_world.to_scale().length < 1e-9: continue
        c = sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8
        p = og._project(c, cf)
        if not p or not (0 <= p[0] <= 1280 and 0 <= p[1] <= 720): continue
        vals.append(og.lum(o.color[:3]) * o.color[3])
    return min(vals) if vals else default

def lum(im): return .2126 * im[..., 0] + .7152 * im[..., 1] + .0722 * im[..., 2]

class Shots:
    def __init__(self, scene):
        self.sc = scene; self.r = light.Renderer(scene)
    def img(self, f, path=None):
        self.sc.frame_set(f)
        buf = self.r.render()
        if path: self.r.render(str(path))
        return np.frombuffer(buf, dtype=np.uint8).reshape(720, 1280, 3).astype(np.float64)
    def close(self): self.r.close()

def grid_objs(): return [o for o in bpy.data.objects if o.name.startswith('Origin grid') and o.type == 'MESH']

def set_hidden(objs, hidden):
    for o in objs: o.hide_render = hidden

def line_profile(d, pmid, pend):
    """Fade profile of one line end from a line-only difference image d (luminance /255)."""
    vx, vy = pend[0] - pmid[0], pend[1] - pmid[1]; ln = math.hypot(vx, vy)
    if ln < 8: return None
    ux, uy = vx / ln, vy / ln; nx, ny = -uy, ux
    xa, xb = int(min(pmid[0], pend[0])) - 8, int(max(pmid[0], pend[0])) + 9
    ya, yb = int(min(pmid[1], pend[1])) - 8, int(max(pmid[1], pend[1])) + 9
    xa, ya = max(xa, 0), max(ya, 0); xb, yb = min(xb, 1280), min(yb, 720)
    if xb - xa < 4 or yb - ya < 4: return None
    YY, XX = np.mgrid[ya:yb, xa:xb]
    T = (XX - pmid[0]) * ux + (YY - pmid[1]) * uy
    N = (XX - pmid[0]) * nx + (YY - pmid[1]) * ny
    sel = (np.abs(N) <= 4) & (T >= 0) & (T < int(ln) + 1)
    nb = int(ln) + 1; ti = np.floor(T[sel]).astype(int); dv = d[ya:yb, xa:xb][sel]
    sums = np.bincount(ti, weights=dv, minlength=nb)[:nb]
    mx = np.zeros(nb); np.maximum.at(mx, ti, dv)
    sm = np.convolve(sums, np.ones(RIPPLE_WIN) / RIPPLE_WIN, mode='same')
    ib = int(np.argmax(sm[:max(3, nb // 2)])); weff = max(sm[ib] / max(mx[max(ib - 1, 0):ib + 2].max(), 1e-6), 1.)
    norm = sm / weff
    outer = norm[int(len(norm) * .25):]; near = norm[int(len(norm) * .75):]; inner = norm[:max(2, int(len(norm) * .25))]
    return dict(px=nb, peak=round(float(norm.max()), 2), max_step=round(float(np.abs(np.diff(near)).max()), 3),
                outer_step=round(float(np.abs(np.diff(outer)).max()), 3), interior_ripple=round(float(np.abs(np.diff(inner)).max()), 3),
                end_last_px=round(float(mx[-1]), 2), end_last5=round(float(norm[-5:].max()), 2))

def measure_fade(shots, sp, f, line_ids):
    """Per-line fade measurement in the real scene at frame f: render with only that line's pieces
    shown vs no grid; profile both ends from 40% of the half length to the end."""
    sc = shots.sc; G = grid_objs()
    set_hidden(G, True); base = lum(shots.img(f))
    cf = og._cam_frame(sc.camera, sc)
    origin, (ax, ay, az) = sp.at(f); origin = Vector(origin); ax, ay = Vector(ax).normalized(), Vector(ay).normalized()
    st = og.state(f, sp)
    rows = []
    for lid, along, off, k, n, principal in og.LINES:
        if lid not in line_ids: continue
        objs = [o for o in G if (' line %s | ' % lid) in o.name]
        set_hidden(G, True); set_hidden(objs, False)
        d = np.clip(lum(shots.img(f)) - base, 0, None)
        dvec, side = (ax, ay) if along == 'x' else (ay, ax)
        h = og.half_extent(along, off) * st['lines'][lid]['grow'] * sp.L
        b = origin + side * (off * sp.L)
        for sgn in (1, -1):
            pe = og._project(b + dvec * (sgn * h), cf); pm = og._project(b + dvec * (sgn * .4 * h), cf)
            if not pe or not pm: continue
            if not (6 <= pe[0] <= 1273 and 6 <= pe[1] <= 713): continue
            pr = line_profile(d, pm, pe)
            if pr: rows.append(dict(line=lid, side=sgn, **pr))
    set_hidden(G, False)
    ok = bool(rows) and all(r['max_step'] <= 2. and r['end_last5'] <= 3. for r in rows)
    return dict(frame=f, lines=len(rows), worst_step=max((r['max_step'] for r in rows), default=None),
                worst_end=max((r['end_last5'] for r in rows), default=None), peak_contrast=max((r['peak'] for r in rows), default=None), pass_=ok, rows=rows)

def line_end_point(sc, sp, f, lid='Px', sgn=1, at=.82):
    cf = og._cam_frame(sc.camera, sc)
    origin, (ax, ay, az) = sp.at(f); origin = Vector(origin)
    for l, along, off, k, n, principal in og.LINES:
        if l != lid: continue
        d = (Vector(ax) if along == 'x' else Vector(ay)).normalized()
        side = (Vector(ay) if along == 'x' else Vector(ax)).normalized()
        h = og.half_extent(along, off) * og.state(f, sp)['lines'][lid]['grow'] * sp.L
        p = og._project(origin + side * off * sp.L + d * sgn * at * h, cf)
        return [round(p[0], 1), round(p[1], 1)] if p else None

def heads_and_labels(shots, f, label_rects):
    """Arrowhead silhouettes (vs a no-heads render) with and without the grid; max grid diff in label rects."""
    sc = shots.sc; G = grid_objs()
    heads = [o for o in sc.objects if o.name.startswith(('Head |', 'Mean • head')) and o.type == 'MESH' and not o.hide_render]
    set_hidden(G, False); full = shots.img(f)
    set_hidden(G, True); nog = shots.img(f)
    set_hidden(heads, True); nohead_nog = shots.img(f)
    set_hidden(G, False); nohead_g = shots.img(f)
    set_hidden(heads, False)
    m0 = np.abs(nog - nohead_nog).max(axis=2) > 40
    m1 = np.abs(full - nohead_g).max(axis=2) > 40
    diff = np.abs(full - nog).max(axis=2)
    lab = max([float(diff[max(int(y0), 0):int(y1) + 1, max(int(x0), 0):int(x1) + 1].max(initial=0)) for x0, y0, x1, y1 in label_rects] or [0.])
    return dict(head_px_nogrid=int(m0.sum()), head_px_grid=int(m1.sum()), head_px_changed=int((m0 != m1).sum()),
                label_max_diff=lab, labels=len(label_rects))


def boundary_check(shots, sp, f):
    """Sample the grid-only difference along the oval edge (rho=1): line ends must not line up into a contour."""
    sc = shots.sc; G = grid_objs()
    set_hidden(G, True); base = lum(shots.img(f))
    set_hidden(G, False); d = np.clip(lum(shots.img(f)) - base, 0, None)
    cf = og._cam_frame(sc.camera, sc)
    origin, (ax, ay, az) = sp.at(f); origin = Vector(origin); ax, ay = Vector(ax).normalized(), Vector(ay).normalized()
    vals = []
    for i in range(360):
        t = 2 * math.pi * i / 360
        p = og._project(origin + (ax * math.cos(t) * og.EX + ay * math.sin(t) * og.EY) * sp.L, cf)
        if not p: continue
        x, y = int(round(p[0])), int(round(p[1]))
        if 1 <= x < 1279 and 1 <= y < 719: vals.append(float(d[y-1:y+2, x-1:x+2].max()))
    vals = np.array(vals) if vals else np.zeros(1)
    return dict(samples=len(vals), max=round(float(vals.max()), 2), mean=round(float(vals.mean()), 2),
                frac_over_3=round(float((vals > 3).mean()), 3), pass_=bool(vals.max() <= 3. or (vals > 3).mean() < .02))
