"""U5-W1: last world-space violation. Axis pills were lens-pinned (depth ~0.026) tracking the
axis words on screen; the whole 82-tick axis grille drifted in world f858-975 to keep the
origin screen-centred (audit flagged only the 16 sampled ticks). Fix, A06-style:
- ticks: per visible span, location held at the span reference pose, x/y thickness scale held
  at the reference (z grow track untouched). Reference = max opacity nearest span middle.
- pills (size/speed/history): anchored to their axis word's world location + fixed offset
  (ray through the pill's reference pixel at the word's depth, minus eps behind the word face),
  world scale from the reference frame, rotation (billboard) untouched.
Grid bake masks: pill rects never overlap the A2 grid extent (size/speed margin >45px);
history pill rect shifts <=16px early in its span, grid corner only. No rebake; grid curves
proved unchanged by signature (B7r method)."""
import bpy, sys, os, json, hashlib, time
import numpy as np
from pathlib import Path
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/atomic')
import bpy_tracks as T
import world_geom as G

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); assert not OUT.exists(), ('refusing overwrite', OUT)
t0 = time.time()

def grid_sig():
    h = hashlib.sha256(); n = 0
    for o in sorted((o for o in bpy.data.objects if o.name.startswith(('Origin grid', 'Common grid'))), key=lambda o: o.name):
        ad = o.animation_data
        if not (ad and ad.action): continue
        n += 1
        for fc in ad.action.fcurves:
            h.update(f'{o.name}{fc.data_path}{fc.array_index}'.encode())
            buf = np.empty(2 * len(fc.keyframe_points), np.float32)
            fc.keyframe_points.foreach_get('co', buf); h.update(buf.tobytes())
    return h.hexdigest(), n

sig0, ngrid = grid_sig(); print('GRID SIG before', sig0[:16], ngrid, 'objects', round(time.time()-t0,1), 's', flush=True)
fr = T.frames(); cpos, cq, F = T.cam_track(fr)
rep = {'ticks': {}, 'pills': {}}

def ref_index(alpha, i0, i1):
    seg = alpha[i0:i1+1]; top = np.flatnonzero(seg >= seg.max() - 1e-6)
    mid = (i1 - i0) / 2; return i0 + int(top[np.argmin(abs(top - mid))])

# --- grille ticks ---
ticks = sorted(o.name for o in bpy.context.scene.objects
               if o.name.startswith(('Axis size ', 'Axis speed ', 'Axis history ')))
assert len(ticks) == 82, len(ticks)
for name in ticks:
    o = T.ob(name); tr = T.read_all(o, fr); vis = T.visible(tr)
    loc = tr['location'].copy(); scl = tr['scale'].copy(); spans = []
    for i0, i1 in T.spans(vis):
        r = ref_index(tr['color'][:, 3], i0, i1)
        var = float(np.linalg.norm(tr['location'][i0:i1+1] - tr['location'][r], axis=1).max())
        assert var <= 0.006, (name, 'authored loc motion in span', var, int(fr[i0]), int(fr[i1]))
        loc[i0:i1+1] = tr['location'][r]
        scl[i0:i1+1, 0] = tr['scale'][r, 0]; scl[i0:i1+1, 1] = tr['scale'][r, 1]
        spans.append(dict(frames=[int(fr[i0]), int(fr[i1])], ref=int(fr[r]), loc_var=round(var, 6),
                          scale_xy=float(tr['scale'][r, 0])))
    T.write(o, 'location', fr, loc); T.write(o, 'scale', fr, scl)
    t2 = T.read_all(o, fr)
    assert np.allclose(t2['location'][vis], loc[vis], atol=1e-6), name
    assert np.allclose(t2['location'][~vis], tr['location'][~vis], atol=1e-6), (name, 'hidden touched')
    assert np.array_equal(t2['rotation_quaternion'], tr['rotation_quaternion']), name
    rep['ticks'][name] = spans
print('TICKS done', round(time.time()-t0,1), 's', flush=True)

# --- pills anchored to axis words ---
for k in ('size', 'speed', 'history'):
    pill = T.ob('Axis pill ' + k); word = T.ob('Axis word ' + k)
    tr = T.read_all(pill, fr); vis = T.visible(tr)
    wtr = T.read_all(word, fr); wvis = T.visible(wtr)
    assert not (vis & ~wvis).any(), (k, 'pill visible without word')
    loc = tr['location'].copy(); scl = tr['scale'].copy(); spans = []
    ys = [v.co.y for v in pill.data.vertices]; half_h = (max(ys) - min(ys)) / 2
    for i0, i1 in T.spans(vis):
        r = ref_index(tr['color'][:, 3], i0, i1)
        cv = G.a06_span_offset(wtr['location'][r], tr['location'][r], cpos[r], cq[r], tr['scale'][r])
        eps = 0.01 * half_h * cv['scale'][1]
        n = G.qrot(G.unit(tr['rotation_quaternion'][i0:i1+1]), [0, 0, 1])
        loc[i0:i1+1] = wtr['location'][i0:i1+1] + cv['offset'] - n * eps
        scl[i0:i1+1] = cv['scale']
        px_old = G.project(cpos[r], cq[r], tr['location'][r], F)
        px_new = G.project(cpos[r], cq[r], loc[r], F)
        offs = []
        for i in range(i0, i1+1):
            offs.append(np.linalg.norm(G.project(cpos[i], cq[i], loc[i], F) -
                                       G.project(cpos[i], cq[i], wtr['location'][i], F)))
        spans.append(dict(frames=[int(fr[i0]), int(fr[i1])], ref=int(fr[r]),
                          depth_ratio=round(cv['ratio'], 3),
                          px_at_ref_old=np.round(px_old, 1).tolist(), px_at_ref_new=np.round(px_new, 1).tolist(),
                          pill_word_px_offset_max=round(float(max(offs)), 2)))
        assert np.linalg.norm(px_new - px_old) <= 1.0, (k, 'ref pixel moved', px_old, px_new)
    T.write(pill, 'location', fr, loc); T.write(pill, 'scale', fr, scl)
    t2 = T.read_all(pill, fr)
    assert np.allclose(t2['location'][vis], loc[vis], atol=1e-6), k
    assert np.allclose(t2['location'][~vis], tr['location'][~vis], atol=1e-6), (k, 'hidden touched')
    assert np.array_equal(t2['rotation_quaternion'], tr['rotation_quaternion']), k
    rep['pills'][pill.name] = spans
print('PILLS done', round(time.time()-t0,1), 's', flush=True)

sig1, _ = grid_sig()
assert sig1 == sig0, 'grid curves changed'
print('GRID SIG after', sig1[:16], 'UNCHANGED')
rep.update(grid_sig=sig0[:16], grid_objects=ngrid, seconds=round(time.time()-t0, 1))
Path('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/u5-w1/report.json').write_text(json.dumps(rep, indent=1))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print('W1 PASS saved', OUT, 'seconds', round(time.time()-t0,1))
