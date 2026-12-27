"""Atomic A04 (Unit 5): the 13 boat vector arrowheads point along their shaft's world direction.
One aspect: head DIRECTION (and the shaft end that meets the head, so shaft, head and pin stay
collinear). Sizes untouched: head length/radius, shaft radius, pin size keep their old keyed values
(arrow sizing is A05, waiting on Hadi's arrow call).

Old (memory.py:198, direction.py:197-199 phase<.56): head ray = p - screen(project(root)...), a
camera-derived direction. New, every frame where the straight shaft is visible:
  dir = (Pin.location - Shaft.location).normalized()      # world tip - root, no camera
  cap = pin - dir * |pin - old cap|                         # authored pin clearance kept
  neck = cap - dir * head_length ; shaft end = neck + dir * head_length * 0.02
Frames where the shaft is hidden (bend: Arc segments carry the line and the head already uses
(p - fork), world) are left untouched and counted.
Asserts per frame: head axis parallel to pin - root (<= 0.01 deg), head on the root->pin line,
head length and radius bit-equal to old, no camera term in the inputs.
Run inside the slot session: blender -b <v7>.blend --python a04_u5_head_world_dir.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mathutils import Vector
import bpy_tracks as T
import world_geom as G

NAMES = 'canoe kayak longship coracle runabout speedboat galleon yacht hovercraft houseboat cutter carrack trireme'.split()

def track_q(d):
    q = Vector(d).to_track_quat('Z', 'Y'); return np.array([q.w, q.x, q.y, q.z])

def run():
    tm = T.Timer('A04'); fr = T.frames(); rep = {}
    totals = dict(frames_rekeyed=0, frames_skipped_shaft_hidden=0)
    for k in NAMES:
        head, shaft, pin = T.ob('Head | ' + k), T.ob('Shaft | ' + k), T.ob('Pin | ' + k)
        H, S, P = T.read_all(head, fr), T.read_all(shaft, fr), T.read_all(pin, fr)
        vh, vs = T.visible(H), T.visible(S)
        todo = vh & vs
        newH = {p: H[p].copy() for p in ('location', 'rotation_quaternion')}
        newS = {p: S[p].copy() for p in ('rotation_quaternion', 'scale')}
        turns = []; bad = []
        for i in np.flatnonzero(todo):
            hq = H['rotation_quaternion'][i] / np.linalg.norm(H['rotation_quaternion'][i])
            hl = H['scale'][i, 2]
            r = G.a04_head(S['location'][i], P['location'][i], H['location'][i], hq, hl)
            if not r['ok']: bad.append(int(fr[i])); continue
            q = track_q(r['dir'])
            newH['location'][i] = r['head_loc']; newH['rotation_quaternion'][i] = q
            sv = r['shaft_end'] - S['location'][i]
            newS['rotation_quaternion'][i] = q
            newS['scale'][i, 2] = np.linalg.norm(sv)
            turns.append(r['turn_deg'])
        assert not bad, f'{k}: head would cross the root at frames {bad[:10]} (pin closer than head+clearance)'
        # keep quaternion sign continuity so linear interpolation never flips through a hidden frame
        for arr in (newH['rotation_quaternion'], newS['rotation_quaternion']):
            for i in range(1, len(arr)):
                if arr[i] @ arr[i - 1] < 0: arr[i] *= -1
        T.write(head, 'location', fr, newH['location']); T.write(head, 'rotation_quaternion', fr, newH['rotation_quaternion'])
        T.write(shaft, 'rotation_quaternion', fr, newS['rotation_quaternion']); T.write(shaft, 'scale', fr, newS['scale'])
        # ---- per-frame asserts, read back from the written curves ----
        H2, S2 = T.read_all(head, fr), T.read_all(shaft, fr)
        assert np.array_equal(H2['scale'], H['scale']), f'{k}: head size changed'
        assert np.allclose(S2['scale'][:, :2], S['scale'][:, :2]), f'{k}: shaft radius changed'
        i = np.flatnonzero(todo)
        if len(i):
            d = G.unit(P['location'][i] - S['location'][i])
            ax = G.qrot(G.unit(H2['rotation_quaternion'][i]), [0, 0, 1])
            err = G.angle_deg(ax, d)
            assert err.max() <= 0.01, f'{k}: head off shaft direction by {err.max():.4f} deg'
            v = H2['location'][i] - S['location'][i]
            off = np.linalg.norm(v - (v * d).sum(1, keepdims=True) * d, axis=1)
            assert off.max() <= 1e-6, f'{k}: head off the root->pin line by {off.max():.2e}'
            sax = G.qrot(G.unit(S2['rotation_quaternion'][i]), [0, 0, 1])
            assert G.angle_deg(sax, d).max() <= 0.01, f'{k}: shaft not along root->pin'
        untouched = ~todo
        assert np.allclose(H2['location'][untouched], H['location'][untouched]), f'{k}: touched a frame outside scope'
        totals['frames_rekeyed'] += int(todo.sum()); totals['frames_skipped_shaft_hidden'] += int((vh & ~vs).sum())
        rep[k] = dict(frames=int(todo.sum()), span=[int(fr[i[0]]), int(fr[i[-1]])] if len(i) else None,
                      turn_deg_max=round(max(turns), 3) if turns else 0, turn_deg_median=round(float(np.median(turns)), 3) if turns else 0,
                      skipped_shaft_hidden=int((vh & ~vs).sum()))
    return tm.report(dict(totals=totals, arrows=rep))

if __name__ == '__main__':
    out = run()
    if os.getenv('A_SAVE'):
        import bpy; bpy.ops.wm.save_as_mainfile(filepath=os.environ['A_SAVE'])
