"""Atomic A07 (Unit 5): tag leader lines become world rods from the boat's pin to its card edge.
One aspect: the two leaders 'Tag | speedboat • leader', 'Tag | houseboat • leader'.
Runs AFTER A06 (reads the cards' new world positions from the scene).

Old (memory.py:167 inkline): a flat stroke at screen depth 1.10 between the pin's pixel and the card
edge pixel, width 1.65 px (constant pixels).
New, every frame the leader is visible:
  start = 'Pin | <boat>' location (world)
  end   = pin + (card - pin) * (1 - ell), ell = 1 / max(|ox|/hw, |oy|/hh, 1) with (ox, oy) the
          pin->card vector in the card's own plane and hw/hh its world half size: the same
          clearance rule plate_tag used in pixels, now in world units.
  radius = fixed world value: old radius at the card span's reference frame x depth ratio
           (pin depth / old stroke depth), so it is 1.65 px wide there and real perspective after.
Asserts per frame: start == pin (<=1e-6), end on the pin->card segment, rod axis along card - pin
(<=0.01 deg), radius constant per span, nothing keyed outside the leader's visible frames."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mathutils import Vector
import bpy_tracks as T
import world_geom as G

TAGS = ['speedboat', 'houseboat']

def run():
    tm = T.Timer('A07'); fr = T.frames(); cpos, cq, F = T.cam_track(fr); rep = {}
    tags = json.loads((T.REPORTS / 'A06-tags.json').read_text())
    for k in TAGS:
        lead = T.ob(f'Tag | {k} • leader'); card = T.ob(f'Tag | {k} • porcelain'); pin = T.ob('Pin | ' + k)
        L, C, P = T.read_all(lead, fr), T.read_all(card, fr), T.read_all(pin, fr)
        lv, cv, pv = T.visible(L), T.visible(C), T.visible(P)
        assert not (lv & ~(cv & pv)).any(), f'{lead.name}: visible without card or pin'
        loc, rot, scl = L['location'].copy(), L['rotation_quaternion'].copy(), L['scale'].copy()
        info = []
        for c0, c1, ref in tags[k]['spans']:
            i0, i1, r = c0 - int(fr[0]), c1 - int(fr[0]), ref - int(fr[0])
            seg = np.arange(i0, i1 + 1); seg = seg[lv[seg]]
            if not len(seg): continue
            rr = r if lv[r] else seg[np.argmin(abs(seg - r))]
            ratio = G.depth(cpos[rr], cq[rr], P['location'][rr]) / G.depth(cpos[rr], cq[rr], L['location'][rr])
            radius = L['scale'][rr, 0] * ratio
            lens, ells = [], []
            for i in seg:
                hw = tags[k]['half_w_mesh'] * C['scale'][i, 0]; hh = tags[k]['half_h_mesh'] * C['scale'][i, 1]
                g = G.a07_leader(P['location'][i], C['location'][i], G.unit(C['rotation_quaternion'][i]), hw, hh)
                assert g['length'] > 1e-6, f'{lead.name}: pin inside its card at frame {fr[i]}'
                q = Vector(g['end'] - g['start']).to_track_quat('Z', 'Y')
                loc[i] = g['start']; rot[i] = [q.w, q.x, q.y, q.z]; scl[i] = [radius, radius, g['length']]
                lens.append(g['length']); ells.append(g['ell'])
            info.append(dict(frames=[int(fr[seg[0]]), int(fr[seg[-1]])], ref=int(fr[rr]), radius_world=round(float(radius), 7),
                             depth_ratio=round(float(ratio), 4), px_width_at_ref=round(float(2 * radius * F / G.depth(cpos[rr], cq[rr], P['location'][rr])), 3),
                             length_world=[round(min(lens), 5), round(max(lens), 5)], ell=[round(min(ells), 4), round(max(ells), 4)]))
        for i in range(1, len(rot)):
            if rot[i] @ rot[i - 1] < 0: rot[i] *= -1
        for p, v in (('location', loc), ('rotation_quaternion', rot), ('scale', scl)): T.write(lead, p, fr, v)
        # ---- asserts, read back ----
        L2 = T.read_all(lead, fr); i = np.flatnonzero(lv)
        assert np.allclose(L2['location'][i], P['location'][i], atol=1e-6), 'start != pin'
        ax = G.qrot(G.unit(L2['rotation_quaternion'][i]), [0, 0, 1]); want = C['location'][i] - P['location'][i]
        assert G.angle_deg(ax, want).max() <= 0.01, 'rod not along pin->card'
        end = L2['location'][i] + ax * L2['scale'][i, 2:3]
        tpar = ((end - P['location'][i]) * G.unit(want)).sum(1) / np.linalg.norm(want, axis=1)
        assert (tpar > 0).all() and (tpar < 1).all(), 'leader end not between pin and card'
        for s in info:
            a, b = s['frames'][0] - int(fr[0]), s['frames'][1] - int(fr[0]); m = lv[a:b + 1]
            assert np.ptp(L2['scale'][a:b + 1][m][:, :2]) <= 1e-12, 'radius varies'
        assert np.allclose(L2['location'][~lv], L['location'][~lv]), 'touched hidden frames'
        rep[lead.name] = dict(spans=info, frames=int(lv.sum()))
    return tm.report(dict(leaders=rep, excluded='memory.py:103/112 print accent/example ink underlines belong to the photo prints (A09, held on Hadi)'))

if __name__ == '__main__':
    run()
    if os.getenv('A_SAVE'):
        import bpy; bpy.ops.wm.save_as_mainfile(filepath=os.environ['A_SAVE'])
