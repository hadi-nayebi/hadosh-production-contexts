"""B7 (Unit 6): points/dots get a fixed world radius. Old build.py point(): u = r*depth(p)/F every frame
(constant pixel size) and the bright core offset toward the camera (p + B*u*.88). New: per visible span,
radius = the old pixel size at the span's reference depth (world radius r*D_ref/F; authored pulses kept),
core offset along one fixed world direction. Home pins are J65's (fix_home_pins), so they are excluded.
Run AFTER B12 (B12 moves Travel pin / House mean point)."""
import time, numpy as np
import b_u6_bpy as g, b_u6_core as K
POINTS = ['Boatness end', 'Joint', 'Travel pin', 'House mean point', 'Average glint']
def apply(sc):
    t0 = time.time(); fr = g.frames(); C, Q, F = g.cam(fr); rows = {}
    for n in POINTS:
        if n not in g.bpy.data.objects: rows[n] = 'absent'; continue
        o, a = g.track(n, fr); oc, c = g.track(n + ' • core', fr)
        nsl, nss, ncl, ncs, rep = K.b7_point(a['location'], a['scale'], c['location'], c['scale'], a['vis'],
                                             a['color'][:, 3], C, Q)
        # hidden frames untouched
        assert np.array_equal(nss[~a['vis']], a['scale'][~a['vis']]) and np.array_equal(ncl[~a['vis']], c['location'][~a['vis']])
        g.bt.write(o, 'scale', fr, nss); g.bt.write(oc, 'scale', fr, ncs); g.bt.write(oc, 'location', fr, ncl)
        rows[n] = rep
    return g.report('B7', t0, dict(status='PASS', points=rows, excluded='Home pin 00-11 (J65 fix_home_pins)'))
