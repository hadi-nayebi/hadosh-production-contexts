"""Atomic B6 (Unit 6): house and fleet arrowheads point along their shaft's WORLD direction.
One aspect: head DIRECTION (plus the shaft end that meets the head, so shaft, head and tip stay collinear).
Sizes untouched (head length/radius, shaft radius, pin size): arrow sizing waits on Hadi (open call).

Old (build.py:81-82): 'House NN' heads lerped toward (end - screen(project(start), depth(end))) during
t 71.22-75.58; (build.py:168): fleet heads 'Head | k' normal = p - screen(project(O1), depth(p)) while
front > 0. Both are camera-derived directions.
New, on every frame where head + shaft are visible AND the head is off the world root->tip line by
> 0.01 deg (frames already on the line are left bit-identical):
  dir  = (tip - root).normalized()          root = shaft location, tip = pin location (world, no camera)
  cap  = tip - dir * |tip - old cap|         authored tip clearance kept
  neck = cap - dir * head_length ; shaft end = neck + dir * head_length * 0.02
Families:  fleet  'Head | k' / 'Shaft | k' / 'Pin | k'           (13 vessels)
           house  'House NN • head' / 'House NN • shaft' / 'Home pin NN'  (12 homes)
Asserts per frame (read back): head axis within 0.01 deg of tip - root, head on the root->tip line
(<=1e-6), head scale bit-equal, shaft radius equal, frames outside scope untouched.
Run: blender -b Direction-06-Ravi-v5.blend --python b6_u6_heads_world_dir.py   (or via run_b6_b9_b10.py)"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '../../../origin-grid/stability/atomic'))]
import numpy as np
from mathutils import Vector
import bpy_tracks as T
import world_geom as G
from pathlib import Path
T.REPORTS = Path(HERE) / 'reports'

FLEET = 'galleon carrack coracle longship canoe kayak speedboat cutter trireme hovercraft houseboat yacht runabout'.split()
TOL_DEG = 0.01

def families():
    out = [(f'Head | {k}', f'Shaft | {k}', f'Pin | {k}') for k in FLEET]
    out += [(f'House {i:02d} • head', f'House {i:02d} • shaft', f'Home pin {i:02d}') for i in range(12)]
    return out

def track_q(d):
    q = Vector(d).to_track_quat('Z', 'Y'); return np.array([q.w, q.x, q.y, q.z])

def run():
    import bpy
    tm = T.Timer('B6'); fr = T.frames(); rep = {}; tot = dict(rekeyed=0, already_world=0, pin_hidden_frames=0)
    for hn, sn, pn in families():
        if hn not in bpy.data.objects:
            rep[hn] = 'absent in scene'; continue
        head, shaft, pin = T.ob(hn), T.ob(sn), T.ob(pn)
        H, S, P = T.read_all(head, fr), T.read_all(shaft, fr), T.read_all(pin, fr)
        vis = T.visible(H) & T.visible(S)
        hq = G.unit(H['rotation_quaternion'])
        d_world = G.unit(P['location'] - S['location'])
        off = G.angle_deg(G.qrot(hq, [0, 0, 1]), d_world)
        todo = vis & (off > TOL_DEG)
        newH = {p: H[p].copy() for p in ('location', 'rotation_quaternion')}
        newS = {p: S[p].copy() for p in ('rotation_quaternion', 'scale')}
        bad = []
        for i in np.flatnonzero(todo):
            r = G.a04_head(S['location'][i], P['location'][i], H['location'][i], hq[i], H['scale'][i, 2])
            if not r['ok']: bad.append(int(fr[i])); continue
            q = track_q(r['dir'])
            newH['location'][i] = r['head_loc']; newH['rotation_quaternion'][i] = q
            newS['rotation_quaternion'][i] = q
            newS['scale'][i, 2] = np.linalg.norm(r['shaft_end'] - S['location'][i])
        assert not bad, f'{hn}: head would cross its root at frames {bad[:10]}'
        for arr in (newH['rotation_quaternion'], newS['rotation_quaternion']):
            for i in range(1, len(arr)):   # B8f: align sign only on rekeyed frames; frames outside scope stay bit-identical
                if todo[i] and arr[i] @ arr[i - 1] < 0: arr[i] *= -1
        if todo.any():
            T.write(head, 'location', fr, newH['location']); T.write(head, 'rotation_quaternion', fr, newH['rotation_quaternion'])
            T.write(shaft, 'rotation_quaternion', fr, newS['rotation_quaternion']); T.write(shaft, 'scale', fr, newS['scale'])
        # ---- asserts, read back from the written curves ----
        H2, S2 = T.read_all(head, fr), T.read_all(shaft, fr)
        assert np.array_equal(H2['scale'], H['scale']), f'{hn}: head size changed'
        assert np.allclose(S2['scale'][:, :2], S['scale'][:, :2]), f'{sn}: shaft radius changed'
        i = np.flatnonzero(vis)
        if len(i):
            ax = G.qrot(G.unit(H2['rotation_quaternion'][i]), [0, 0, 1])
            err = G.angle_deg(ax, d_world[i]); assert err.max() <= TOL_DEG, f'{hn}: off world shaft by {err.max():.4f} deg'
            v = H2['location'][i] - S['location'][i]; d = d_world[i]
            lat = np.linalg.norm(v - (v * d).sum(1, keepdims=True) * d, axis=1)
            assert lat[todo[i]].max(initial=0) <= 1e-6, f'{hn}: head off root->tip line by {lat.max():.2e}'
        keep = ~todo
        for p in ('location', 'rotation_quaternion'):
            assert np.allclose(H2[p][keep], H[p][keep], atol=1e-7), f'{hn}: touched a frame outside scope ({p})'
        tot['rekeyed'] += int(todo.sum()); tot['already_world'] += int((vis & ~todo).sum())
        tot['pin_hidden_frames'] += int((todo & ~T.visible(P)).sum())
        j = np.flatnonzero(todo)
        rep[hn] = dict(frames_rekeyed=int(todo.sum()), window=[int(fr[j[0]]), int(fr[j[-1]])] if len(j) else None,
                       turn_deg_max=round(float(off[todo].max()), 3) if len(j) else 0.0)
    win = [w['window'] for w in rep.values() if isinstance(w, dict) and w['window']]
    return tm.report(dict(totals=tot, render_window=[min(w[0] for w in win), max(w[1] for w in win)] if win else None, heads=rep))

if __name__ == '__main__':
    run()
    if os.getenv('B_SAVE'):
        import bpy; bpy.ops.wm.save_as_mainfile(filepath=os.environ['B_SAVE'])
