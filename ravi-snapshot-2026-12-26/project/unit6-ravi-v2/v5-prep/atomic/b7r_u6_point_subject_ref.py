"""B7r (U6-point, Dec 24 2026): re-reference B7 point sizes from MEANING, not span midpoint.
B7 gave each point one world radius from the full-opacity frame nearest its span's middle. Where the
camera later (or earlier) comes ~10x closer, the point became a ball (House mean point 116 px wide at
f2346; Joint ~123 px and Boatness end ~49 px across at f1474-1687). Reference = the moment the point is
the subject of the narration (words-u6.json, scene clock):
  House mean point  f2346  landing, "The direction we followed was its average."   (Ravi's decision)
  Boatness end      f1505  "...from the tip of boatness"
  Joint             f1479  "That little step..."  (the step's start, same spot as the boatness tip)
Travel pin (ratio 2.4 < 3) and Average glint (ratio 1.07) keep B7's reference.
Edit: on the B7 span only, sphere scale, core scale and core offset x c = D(new ref)/D(old ref).
Exact, because B7 made scale = orig * D_old/D(f); so new = orig * D_new/D(f): one world radius,
authored pulses kept, nothing camera-derived per frame. Grid bake (#14/#17) does not read these
objects (rect patterns: og.LABEL_PATTERNS minus drum + 'housing'; constant shaft floor), so the
baked file is edited directly; an assert proves every 'Origin grid' curve is untouched.
  blender -b <in.blend> -t 2 --python-exit-code 1 -P b7r_u6_point_subject_ref.py -- OUT.blend [PROOFDIR frames]
"""
import sys, json, time, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import bpy, numpy as np
import b_u6_bpy as g, b_u6_core as K

NEWREF = {'House mean point': 2346, 'Boatness end': 1505, 'Joint': 1479}
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); assert not OUT.exists(), ('refusing overwrite', OUT)
b7 = json.loads((HERE / 'reports' / 'B7.json').read_text())['points']

def grid_sig():
    h = hashlib.sha256()
    for o in sorted((o for o in bpy.data.objects if o.name.startswith('Origin grid')), key=lambda o: o.name):
        ad = o.animation_data
        if not (ad and ad.action): continue
        for fc in ad.action.fcurves:
            h.update(f'{o.name}{fc.data_path}{fc.array_index}'.encode())
            buf = np.empty(2 * len(fc.keyframe_points), np.float32); fc.keyframe_points.foreach_get('co', buf); h.update(buf.tobytes())
    return h.hexdigest()

t0 = time.time(); sig0 = grid_sig(); t_sig = time.time() - t0
fr = g.frames(); C, Q, F = g.cam(fr); f0 = int(fr[0]); rows = {}
for n, fnew in NEWREF.items():
    o, a = g.track(n, fr); oc, c = g.track(n + ' • core', fr)
    span = b7[n][0]; i0, i1 = span['frames']; iold = span['ref']; inew = fnew - f0
    assert i0 <= inew <= i1, (n, 'new ref outside B7 span', fnew, i0 + f0, i1 + f0)
    vis = a['vis']; assert vis[inew], (n, 'point hidden at new ref', fnew)
    D = K.depth(C, Q, a['location'])
    assert abs(D[iold] - span['D_ref']) <= 1e-5 * max(1, span['D_ref']), (n, 'B7 ref depth mismatch', D[iold], span['D_ref'])
    k = D[inew] / D[iold]; s = slice(i0, i1 + 1)
    ss, cs, cl, sl = a['scale'].copy(), c['scale'].copy(), c['location'].copy(), a['location']
    nss, ncs, ncl = ss.copy(), cs.copy(), cl.copy()
    nss[s] *= k; ncs[s] *= k; ncl[s] = sl[s] + (cl[s] - sl[s]) * k
    # asserts: world radius constant over span up to authored pulse ratio (same as before x k), outside span untouched,
    # pixel radius at the new ref = the pre-B7 (constant-px build) pixel radius there.
    out_s = np.ones(len(fr), bool); out_s[s] = False
    assert np.array_equal(nss[out_s], ss[out_s]) and np.array_equal(ncl[out_s], cl[out_s])
    px_now = ss[:, 0] * F / D; px_new = nss[:, 0] * F / D
    px_pre_b7_at_new = px_now[inew] * D[inew] / D[iold]
    assert abs(px_new[inew] - px_pre_b7_at_new) <= 1e-6 * px_pre_b7_at_new
    g.bt.write(o, 'scale', fr, nss); g.bt.write(oc, 'scale', fr, ncs); g.bt.write(oc, 'location', fr, ncl)
    vv = vis & (a['color'][:, 3] > .5)
    rows[n] = dict(span=[i0 + f0, i1 + f0], old_ref=iold + f0, new_ref=fnew, factor=float(k),
                   px_radius_at_new_ref=float(px_new[inew]), px_radius_max_visible=float(px_new[vis].max()),
                   px_radius_min_opaque=float(px_new[vv].min()) if vv.any() else None,
                   frames_opaque_under_3px_diameter=int((vv & (px_new * 2 < 3)).sum()),
                   samples={int(f): round(float(px_new[f - f0]), 2) for f in range(i0 + f0, i1 + f0 + 1, 50)})
assert grid_sig() == sig0, 'grid curves changed'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), relative_remap=True)
rep = dict(job='B7r', seconds=round(time.time() - t0, 2), status='PASS', grid_sig=sig0[:16], grid_sig_s=round(t_sig, 2), points=rows)
(HERE / 'reports' / 'B7r.json').write_text(json.dumps(rep, indent=1))
print('B7r PASS', json.dumps({n: (r['new_ref'], round(r['factor'], 4), round(r['px_radius_at_new_ref'], 2), round(r['px_radius_max_visible'], 2)) for n, r in rows.items()}))
if len(argv) >= 3:
    sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/work/project/unit-05')
    import light
    pd = Path(argv[1]); pd.mkdir(parents=True, exist_ok=True); scn = bpy.context.scene; r = light.Renderer(scn)
    for f in [int(x) for x in argv[2].split(',')]:
        scn.frame_set(f); (pd / ('f%04d.ppm' % f)).write_bytes(b'P6 1280 720 255\n' + bytes(r.render())); print('PROOF', f, flush=True)
    r.close()
print('B7r DONE', round(time.time() - t0, 1))
