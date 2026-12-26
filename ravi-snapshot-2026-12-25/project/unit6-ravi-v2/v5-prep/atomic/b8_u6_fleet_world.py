"""B8 (Unit 6): fleet vessel models (models.py:66-73, put(...screen(x,y,1.4)...)) leave the lens.
Each vessel (all its ink roles together) gets, per visible span, one world pose: the ray it was drawn on at
the reference frame, at the depth of the boat cluster's mean point M, scaled so it reads the same size there.
Authored rocking (turn) is kept as world rotation; position and scale are world-fixed. See b_u6_core.b8_vessel."""
import re, time, numpy as np
import b_u6_bpy as g, b_u6_core as K
VESSELS = ('houseboat', 'cutter', 'carrack', 'kayak', 'liner')
def mean_point(fr):
    for n in ('Step • original • shaft', 'Joint'):
        if n in g.bpy.data.objects:
            o, t = g.track(n, fr); L = t['location'][t['vis']]
            assert len(L) and np.ptp(L, 0).max() <= 1e-6, (n, 'mean point not constant')
            return L[0], n
    raise AssertionError('no mean-point object (Step • original • shaft / Joint)')
def apply(sc):
    t0 = time.time(); fr = g.frames(); C, Q, F = g.cam(fr); M, src = mean_point(fr)
    pat = re.compile(r'^(%s) \| (\w+)$' % '|'.join(VESSELS)); groups = {}
    for o in g.bpy.data.objects:
        m = pat.match(o.name)
        if m: groups.setdefault(m.group(1), []).append(o.name)
    assert groups, 'no vessel objects found'
    out = {}
    for v, names in sorted(groups.items()):
        parts, objs = {}, {}
        for n in names:
            o, t = g.track(n, fr); objs[n] = o
            parts[n] = dict(loc=t['location'], rot=t['rotation_quaternion'], scale=t['scale'], vis=t['vis'], alpha=t['color'][:, 3])
        vu = np.any([p['vis'] for p in parts.values()], 0); au = np.max([p['alpha'] * p['vis'] for p in parts.values()], 0)
        new, rep = K.b8_vessel(parts, vu, au, C, Q, M)
        for n, o in objs.items():
            hid = ~parts[n]['vis']
            assert np.array_equal(new[n]['loc'][hid], parts[n]['loc'][hid]), (n, 'hidden frames touched')
            g.bt.write(o, 'location', fr, new[n]['loc']); g.bt.write(o, 'rotation_quaternion', fr, new[n]['rot'])
            g.bt.write(o, 'scale', fr, new[n]['scale'])
        out[v] = dict(objects=names, spans=rep)
    return g.report('B8', t0, dict(status='PASS', mean_point=list(M), mean_point_from=src, vessels=out))
