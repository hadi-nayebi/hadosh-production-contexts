"""Cheap framing preview (no Blender): projects the v5 straight/bend geometry with the same camera maths as scene_u05_v5.py
and draws lines with PIL, so cameras can be fitted before any Cycles render. usage: preview.py shots.json outdir [panels]"""
import json, sys, os, math
import numpy as np
from PIL import Image, ImageDraw
SH = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
ONLY = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'data_u05_v5.json'))); W = D['words']
def tipvec(wd, R):
    k = D['film_k']; Dc = D['film_cam_D']; al = wd['speed'] * R; f = (Dc - al) / Dc
    return np.array([al, wd['film_px'][0] * k * f, wd['film_px'][1] * k * f])
def cam(shot):
    e = np.array(shot['eye'], float); t = np.array(shot['target'], float); f = t - e; f /= np.linalg.norm(f)
    u = np.array(shot.get('up', (0, 0, 1)), float)
    if abs(f @ (u / np.linalg.norm(u))) > 0.9: u = np.array([0, 1, 0.])
    x = np.cross(f, u); x /= np.linalg.norm(x); y = np.cross(x, f)
    sc = shot.get('lens', 50) / 36 * 1280
    def P(p):
        d = np.array(p) - e; z = d @ f
        return (640 + (d @ x) / z * sc, 360 - (d @ y) / z * sc, z)
    return P
def hermite(P0, m0, P1, m1, n=30):
    o = []
    for k in range(n + 1):
        t = k / n; o.append(P0 * (2*t**3 - 3*t**2 + 1) + m0 * (t**3 - 2*t**2 + t) + P1 * (-2*t**3 + 3*t**2) + m1 * (t**3 - t**2))
    return o
res = {}
for shot in SH:
    n = shot['panel']
    if ONLY and str(n) not in ONLY: continue
    P = cam(shot); im = Image.new('RGB', (1280, 720), (8, 10, 14)); d = ImageDraw.Draw(im); info = {}
    a = np.array(shot.get('axis', (1, 0, 0)), float)
    if shot['kind'] == 'straight':
        T0 = np.array(shot.get('T0', (0, 0, 0)), float); F = T0 - a * shot['D']; R = shot.get('R', 1.6)
        tips = {w['name']: T0 + tipvec(w, R) for w in W}
        for w in W:
            pts = [P(F + (tips[w['name']] - F) * s) for s in np.linspace(0, 1, 40)]
            pts = [(x, y) for x, y, z in pts if z > 0.05]
            d.line(pts, fill=w['col'], width=3); x, y, z = P(tips[w['name']]); d.ellipse([x-7, y-7, x+7, y+7], fill=w['col']); info[w['name']] = (round(x), round(y))
        if shot.get('average'):
            av = sum(tipvec(w, R) for w in W) / len(W); tp = T0 + av
            pts = [P(F + (tp - F) * s) for s in np.linspace(0, 1, 40)]; pts = [(x, y) for x, y, z in pts if z > 0.05]
            d.line(pts, fill='#fff6dc', width=7); x, y, z = P(tp); info['average'] = (round(x), round(y))
        x, y, z = P(F); info['far_origin'] = (round(x), round(y), round(z, 2)); d.ellipse([x-6, y-6, x+6, y+6], fill='#fff3c4')
    elif shot['kind'] == 'bend':
        O = np.array(shot.get('origin', (0, 0, 0)), float); L = shot['L']; R = shot['R']; eps = shot.get('eps', .025); k0, k1 = shot.get('k0', .35), shot.get('k1', .9)
        mean = sum(tipvec(w, R) for w in W) / len(W)
        for w in W:
            c = tipvec(w, R) - mean
            if w['name'] in shot.get('dir_override', {}): c = np.array(shot['dir_override'][w['name']])
            ax = c @ a; lat = c - a * ax; ln = lat / np.linalg.norm(lat)
            fa = max(-.75, min(.9, ax / np.linalg.norm(c))); fl = max(shot.get('lat_min', .5), math.sqrt(max(0, 1 - fa * fa)))
            dd = ln * fl + a * fa; dd /= np.linalg.norm(dd); de = ln * eps
            pts = [O - a * L + de] + hermite(O + de, a * k0 * R, O + dd * R, dd * k1 * R)
            pp = [P(p) for p in pts]; d.line([(x, y) for x, y, z in pp if z > .05], fill=w['col'], width=3)
            x, y, z = pp[-1]; d.ellipse([x-7, y-7, x+7, y+7], fill=w['col']); info[w['name']] = (round(x), round(y))
    inside = sum(1 for k, v in info.items() if k not in ('far_origin', 'average') and 20 < v[0] < 1260 and 20 < v[1] < 700)
    d.text((10, 10), f"P{n} tips in frame {inside}/13", fill='white')
    im.save(os.path.join(OUT, 'pv%02d.png' % n)); res[n] = (inside, info)
    print(n, inside, info.get('far_origin'))
json.dump(res, open(os.path.join(OUT, 'preview.json'), 'w'))
