"""U6-close probe (read-only): v5d-baked vs original v5 tracks for the close-passage objects."""
import sys, os, json
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE), str(HERE.parents[2] / 'origin-grid' / 'stability' / 'atomic')]
import bpy, numpy as np
import bpy_tracks as T
import b_u6_core as K
ORIG = str(HERE.parent / 'Direction-06-Ravi-v5.blend')
NAMES = ['houseboat | detail', 'houseboat | gold', 'houseboat | line', 'houseboat | rim', 'Boatness', 'Destination',
         'To mean', 'Houseboat tip', 'Outside hull', 'Step • original • head', 'Step • original • shaft',
         'Arrow base | Step • original', 'Pin | houseboat', 'Boatness end', 'House mean • head', 'Step • copy • head',
         'Mean • head', 'Step • original • shaft']
out = {}
fr = T.frames(); C, Q, F = T.cam_track(fr); out['F'] = F
M = np.array([3.7959060668945312, 2.220395803451538, 1.0300931930541992])
FR = [1363, 1440, 1460, 1479, 1505, 1600, 1650, 1700, 1740, 1770, 1800, 1882, 1995, 2100, 2116]
out['camdist_M'] = {f: round(float(np.linalg.norm(C[f - 1] - M)), 4) for f in FR}
out['depth_M'] = {f: round(float(K.depth(C[f - 1:f], Q[f - 1:f], M[None])[0]), 4) for f in FR}
mv = np.r_[False, np.linalg.norm(np.diff(C, axis=0), axis=1) > 1e-9]
out['cam_moving_runs'] = [list(map(int, s)) for s in K.spans(mv)]
names_present = list(dict.fromkeys(n for n in NAMES if n in bpy.data.objects))
out['missing'] = [n for n in NAMES if n not in bpy.data.objects]
info = {}
for n in dict.fromkeys(names_present):
    o = bpy.data.objects[n]; ad = o.animation_data
    d = dict(type=o.type, parent=o.parent.name if o.parent else None, rot_mode=o.rotation_mode,
             action=ad.action.name if ad and ad.action else None,
             channels=sorted({fc.data_path for fc in ad.action.fcurves}) if ad and ad.action else [])
    try:
        tr = T.read_all(o, fr); vis = T.visible(tr)
        d['vis_spans'] = [[int(a) + 1, int(b) + 1] for a, b in K.spans(vis)]
        px = {}
        for f in FR:
            i = f - 1
            if not vis[i]: continue
            p = tr['location'][i]; z = float(K.depth(C[i:i + 1], Q[i:i + 1], p[None])[0])
            L = K.qrot(Q[i], [1., 0, 0]); U = K.qrot(Q[i], [0, 1., 0]); dd = p - C[i]
            px[f] = dict(x=round(640 + F * float(dd @ L) / z, 1), y=round(360 - F * float(dd @ U) / z, 1), z=round(z, 4),
                         s=[round(float(v), 6) for v in tr['scale'][i]], a=round(float(tr['color'][i, 3]), 3))
        d['at'] = px
    except Exception as e:
        d['err'] = repr(e)
    info[n] = d
out['v5d'] = info
# original v5 tracks
with bpy.data.libraries.load(ORIG, link=False) as (src, dst):
    req = [n for n in names_present if n in src.objects]; dst.objects = list(req)
loaded = {n: o for n, o in zip(req, dst.objects) if o is not None}
cmp = {}
for n, oo in loaded.items():
    o = bpy.data.objects[n]
    a1 = oo.animation_data.action if oo.animation_data else None; a0 = o.animation_data.action if o.animation_data else None
    res = {}
    if a0 and a1:
        for fc in a0.fcurves:
            f1 = a1.fcurves.find(fc.data_path, index=fc.array_index)
            if f1 is None: res[f'{fc.data_path}[{fc.array_index}]'] = 'missing in v5'; continue
            v0 = np.array([fc.evaluate(float(f)) for f in fr[::7]]); v1 = np.array([f1.evaluate(float(f)) for f in fr[::7]])
            dmax = float(np.abs(v0 - v1).max())
            if dmax > 1e-7: res[f'{fc.data_path}[{fc.array_index}]'] = round(dmax, 7)
    cmp[n] = dict(orig_name=oo.name, diffs=res)
out['v5d_vs_v5'] = cmp
print('PROBE ' + json.dumps(out, default=float))
(HERE / 'probes' / 'probe_u6close.json').write_text(json.dumps(out, indent=1, default=float))
