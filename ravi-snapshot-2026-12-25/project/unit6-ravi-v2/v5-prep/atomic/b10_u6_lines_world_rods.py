"""Atomic B10 (Unit 6): traces, bracket arcs, leaders and the pointer become world rods between world anchors,
with a fixed world thickness. Runs AFTER B9 (label ends read the labels' new world positions).
One aspect: these line objects' POSITION/DIRECTION/LENGTH and width source.

Old (build.py:92, 259, 262, 278, 288, 299, 306-307, 323, 349 via stage.inkline -> screen(x,y,1.10)): flat
strokes 1.10 in front of the lens between two pixels, width in constant pixels.
New: each END is converted on its own with u6_world.world_span against its anchor (pin, label, family mean,
static point): held world-fixed while the camera moves, authored motion carried only while the camera is
still, exact same pixel at the span ref frame. The rod runs start -> end every frame. Radius = old radius x
depth ratio at the ref frame (mean of the two ends), then constant: same px width there, real perspective after.
Asserts per frame: rod starts at its start point (<=1e-6), axis along end - start (<=0.01 deg), length
matches (<=1e-6), each end's offset from its anchor unchanged wherever the camera moved, radius constant per
span, hidden/deferred frames untouched. A line with a camera-riding anchor (vessels before B8) is left
untouched and reported 'deferred'.
Excluded: 'Axis j i' (J65), drum ink lines (B11), 'Registration'/'Traveller' (already world line())."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '../../../origin-grid/stability/atomic'))]
import numpy as np
from pathlib import Path
from mathutils import Vector
import bpy_tracks as T
import world_geom as G
import u6_world as W
from b9_u6_labels_world_anchor import FAMILIES
T.REPORTS = Path(HERE) / 'reports'

def fam(g): return ('mean', [f'Pin | {k}' for k in FAMILIES[g]])
HB, CT = ('obj', 'Pin | houseboat'), ('obj', 'Pin | cutter')
def lab(n): return ('obj', n)
LINES = {
    'ID houseboat • leader': (HB, lab('ID houseboat')), 'ID cutter • leader': (CT, lab('ID cutter')),
    'Trace houseboat': (HB, lab('Follow houseboat')), 'Trace cutter': (CT, lab('Follow cutter')),
    **{f'Arc {g} {i}': (fam(g), fam(g)) for g in range(4) for i in range(12)},
    'Voyage pointer': (lab('Voyage'), fam(3)),
    'To mean': (('static', 'Boatness end'), lab('Boatness')),
    'Houseboat tip': (HB, lab('Destination')), 'Outside hull': (lab('Destination'), lab('Destination')),
    'Source': (lab('Common origin'), ('static', 'Distant | hearth')),
    'Long label': (('static', 'House mean point'), lab('House')),
}

def run():
    import bpy
    tm = T.Timer('B10'); fr = T.frames(); cpos, cq, F = T.cam_track(fr); still = W.cam_still(cpos, cq); rep = {}
    for name, (sa, sb) in LINES.items():
        if name not in bpy.data.objects: rep[name] = 'absent in scene'; continue
        o = T.ob(name); tr = T.read_all(o, fr); vis = T.visible(tr)
        ax0 = G.qrot(G.unit(tr['rotation_quaternion']), [0, 0, 1])
        A, B = tr['location'], tr['location'] + ax0 * tr['scale'][:, 2:3]         # old ends (world)
        loc, rot, scl = A.copy(), tr['rotation_quaternion'].copy(), tr['scale'].copy()
        touched = np.zeros(len(fr), bool); info = []; ends = {}
        for i0, i1 in T.spans(vis):
            r = W.ref_index(tr['color'][:, 3], i0, i1, name)
            aa, ab = W.anchor_track(sa, fr, r), W.anchor_track(sb, fr, r)
            if W.riding(aa, i0, i1, cpos, cq) or W.riding(ab, i0, i1, cpos, cq):
                info.append(dict(frames=[int(fr[i0]), int(fr[i1])], deferred='an anchor is lens-pinned (B8 first)')); continue
            na, ra, _ = W.world_span(A, aa, i0, i1, r, cpos, cq, still)
            nb, rb, _ = W.world_span(B, ab, i0, i1, r, cpos, cq, still)
            radius = tr['scale'][r, 0] * (ra + rb) / 2
            for j, i in enumerate(range(i0, i1 + 1)):
                v = nb[j] - na[j]; l = float(np.linalg.norm(v))
                assert l > 1e-7, f'{name}: zero-length rod at frame {fr[i]}'
                q = Vector(v).to_track_quat('Z', 'Y')
                loc[i] = na[j]; rot[i] = [q.w, q.x, q.y, q.z]; scl[i] = [radius, radius, l]
            touched[i0:i1 + 1] = True; ends[(i0, i1)] = (na, nb, aa, ab)
            info.append(dict(frames=[int(fr[i0]), int(fr[i1])], ref=int(fr[r]), radius_world=float(radius),
                             px_width_at_ref=round(float(2 * radius * F / G.depth(cpos[r], cq[r], na[r - i0])), 3),
                             old_px_width=round(float(2 * tr['scale'][r, 0] * F / G.depth(cpos[r], cq[r], A[r])), 3)))
        for i in range(1, len(rot)):   # B8f: align sign only on rewritten frames; others stay bit-identical
            if touched[i] and rot[i] @ rot[i - 1] < 0: rot[i] *= -1
        if touched.any():
            for p, v in (('location', loc), ('rotation_quaternion', rot), ('scale', scl)): T.write(o, p, fr, v)
        # ---- asserts, read back ----
        L2 = T.read_all(o, fr)
        for (i0, i1), (na, nb, aa, ab) in ends.items():
            s = slice(i0, i1 + 1)
            assert np.allclose(L2['location'][s], na, atol=1e-6), f'{name}: start moved'
            ax = G.qrot(G.unit(L2['rotation_quaternion'][s]), [0, 0, 1])
            assert G.angle_deg(ax, nb - na).max() <= 0.01, f'{name}: axis off start->end'
            assert np.allclose(L2['scale'][s, 2], np.linalg.norm(nb - na, axis=1), atol=1e-6), f'{name}: length'
            assert np.ptp(L2['scale'][s, :2]) <= 1e-12, f'{name}: radius varies'
            m = np.zeros(len(fr), bool); m[s] = True
            full_a = np.zeros((len(fr), 3)); full_a[s] = na; full_b = np.zeros((len(fr), 3)); full_b[s] = nb
            W.check_world(full_a, aa, still, m, name + ' start'); W.check_world(full_b, ab, still, m, name + ' end')
        for p in ('location', 'rotation_quaternion', 'scale'):
            assert np.allclose(L2[p][~touched], tr[p][~touched], atol=1e-7), f'{name}: touched hidden/deferred frames'
        rep[name] = dict(spans=info)
    wins = [s['frames'] for v in rep.values() if isinstance(v, dict) for s in v['spans'] if 'deferred' not in s]
    return tm.report(dict(render_window=[min(w[0] for w in wins), max(w[1] for w in wins)] if wins else None, lines=rep))

if __name__ == '__main__':
    run()
    if os.getenv('B_SAVE'):
        import bpy; bpy.ops.wm.save_as_mainfile(filepath=os.environ['B_SAVE'])
