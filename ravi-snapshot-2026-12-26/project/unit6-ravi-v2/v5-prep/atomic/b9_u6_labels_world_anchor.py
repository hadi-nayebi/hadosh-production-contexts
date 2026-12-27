"""Atomic B9 (Unit 6): labels get world anchors; they only turn to face the camera (rotation only).
One aspect: label POSITION and SIZE source (lens-pinned at pixel x,y, 0.83 in front of the lens -> world).

Old (build.py:93, 240, 256-301, 322, 348 via stage.label -> face -> screen(x,y,.83)): pinned at a pixel.
New, per visible span (see u6_world.world_span): anchor(f) + world offset; size = old size x depth ratio at
the span ref frame, so at that frame the label sits on the same pixel at the same 16/20 px size (the
c_labels sizes are kept) and the grow-from-dot curve keeps its shape. While the camera moves the label rides
only its anchor. Rotation keys untouched (camera-facing billboard).
Anchors (world objects only):
  ID / Follow houseboat|cutter -> 'Pin | houseboat|cutter'      Use 0-3 -> mean of that family's pins
  Boatness  -> static 'Boatness end' (M)       Destination -> 'Pin | houseboat'
  Common origin -> static 'Distant | hearth' (O1)   House -> static 'House mean point' (H)
  Role houseboat|cutter -> 'houseboat|cutter | rim'   Voyage -> 'liner | rim'
     (vessels are lens-pinned until B8; while an anchor still rides the camera the label is left untouched
      and reported 'deferred: anchor lens-pinned (B8 first)' - never anchored to a camera-riding object)
Excluded: drum engraved words (B11, Hadi's call), 'Axis j i' (J65).
Asserts per frame: wherever the camera moves, offset from the anchor unchanged (<=1e-6); at the ref frame
same pixel (<=0.05 px) and same size; scale/old-scale constant per span; rotation bit-equal; hidden frames
untouched. Writes reports/B9.json; B10 reads the new label positions from the scene."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '../../../origin-grid/stability/atomic'))]
import numpy as np
from pathlib import Path
import bpy_tracks as T
import world_geom as G
import u6_world as W
T.REPORTS = Path(HERE) / 'reports'

FAMILIES = [('galleon', 'carrack', 'coracle', 'longship'), ('canoe', 'kayak', 'speedboat'),
            ('cutter', 'trireme', 'hovercraft'), ('houseboat', 'yacht', 'runabout')]
LABELS = {
    'ID houseboat': ('obj', 'Pin | houseboat'), 'ID cutter': ('obj', 'Pin | cutter'),
    'Follow houseboat': ('obj', 'Pin | houseboat'), 'Follow cutter': ('obj', 'Pin | cutter'),
    **{f'Use {g}': ('mean', [f'Pin | {k}' for k in fam]) for g, fam in enumerate(FAMILIES)},
    'Boatness': ('static', 'Boatness end'), 'Destination': ('obj', 'Pin | houseboat'),
    'Common origin': ('static', 'Distant | hearth'), 'House': ('static', 'House mean point'),
    'Role houseboat': ('obj', 'houseboat | rim'), 'Role cutter': ('obj', 'cutter | rim'),
    'Voyage': ('obj', 'liner | rim'),
}

def run():
    import bpy
    tm = T.Timer('B9'); fr = T.frames(); cpos, cq, F = T.cam_track(fr); still = W.cam_still(cpos, cq); rep = {}
    for name, spec in LABELS.items():
        if name not in bpy.data.objects: rep[name] = 'absent in scene'; continue
        o = W.ob_any(name); tr = W.track(o, fr); vis = T.visible(tr)
        loc, scl = tr['location'].copy(), tr['scale'].copy(); info = []; touched = np.zeros(len(fr), bool)
        for i0, i1 in T.spans(vis):
            r = W.ref_index(tr['color'][:, 3], i0, i1, name)
            anc = W.anchor_track(spec, fr, r)
            if W.riding(anc, i0, i1, cpos, cq):
                info.append(dict(frames=[int(fr[i0]), int(fr[i1])], deferred='anchor lens-pinned (B8 first)')); continue
            new, ratio, off = W.world_span(tr['location'], anc, i0, i1, r, cpos, cq, still)
            loc[i0:i1 + 1] = new; scl[i0:i1 + 1] = tr['scale'][i0:i1 + 1] * ratio; touched[i0:i1 + 1] = True
            px_old = G.project(cpos[r], cq[r], tr['location'][r], F); px_new = G.project(cpos[r], cq[r], new[r - i0], F)
            assert np.abs(px_new - px_old).max() <= 0.05, f'{name}: moved {px_new - px_old} px at ref'
            pxo = np.array([G.project(cpos[i], cq[i], tr['location'][i], F) for i in range(i0, i1 + 1)])
            pxn = np.array([G.project(cpos[i], cq[i], new[i - i0], F) for i in range(i0, i1 + 1)])
            moving = ~still[i0:i1 + 1]
            info.append(dict(frames=[int(fr[i0]), int(fr[i1])], ref=int(fr[r]), anchor=str(spec), depth_ratio=round(float(ratio), 4),
                             camera_moving_frames=int(moving.sum()),
                             px_move_vs_old_max=round(float(np.linalg.norm(pxn - pxo, axis=1).max()), 1)))
        if touched.any():
            T.write(o, 'location', fr, loc); T.write(o, 'scale', fr, scl)
        # ---- asserts, read back ----
        t2 = W.track(o, fr)
        assert np.array_equal(t2['rot'], tr['rot']), f'{name}: rotation changed'
        assert np.allclose(t2['location'][~touched], tr['location'][~touched]), f'{name}: touched hidden/deferred frames'
        for s in info:
            if 'deferred' in s: continue
            i0, i1 = s['frames'][0] - int(fr[0]), s['frames'][1] - int(fr[0])
            anc = W.anchor_track(LABELS[name], fr, s['ref'] - int(fr[0]))
            m = np.zeros(len(fr), bool); m[i0:i1 + 1] = True
            W.check_world(t2['location'], anc, still, m, name)
            k = t2['scale'][i0:i1 + 1] / np.where(tr['scale'][i0:i1 + 1] == 0, 1, tr['scale'][i0:i1 + 1])
            ok = tr['scale'][i0:i1 + 1] > 1e-8
            assert np.ptp(k[ok]) <= 1e-6 * max(1, k[ok].max()), f'{name}: size ratio varies in span'
        face = None
        if tr['rot_mode'] == 'rotation_quaternion' and vis.any():
            face = round(float(G.angle_deg(G.qrot(G.unit(tr['rot'][vis]), [0, 0, 1]), G.qrot(cq[vis], [0, 0, 1])).max()), 3)
        rep[name] = dict(spans=info, rotation=tr['rot_mode'], face_dev_deg_max=face)
    wins = [s['frames'] for v in rep.values() if isinstance(v, dict) for s in v['spans'] if 'deferred' not in s]
    return tm.report(dict(render_window=[min(w[0] for w in wins), max(w[1] for w in wins)] if wins else None, labels=rep))

if __name__ == '__main__':
    run()
    if os.getenv('B_SAVE'):
        import bpy; bpy.ops.wm.save_as_mainfile(filepath=os.environ['B_SAVE'])
