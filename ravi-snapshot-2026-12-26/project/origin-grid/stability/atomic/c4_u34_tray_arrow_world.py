"""C4-arrows, Units 3/4 (tray scenes): arrow SIZE in world space. One aspect.

What the delivered tray arrows are (measured from code, Dec 24 2026):
  * Each head is a static cone MESH ('Arrowhead*', plane.cone) in its arrow's world space, doubled once
    by kit upgrade_rodcone_head; shafts are static rods. No per-frame camera scaling exists in these
    units (parent keys are draw-on/glow/exit timing only). So sizes are already world constants.
  * The one camera-derived piece: kit separate_tray_heads chose each head's shrink factor from
    SCREEN triangles at sampled camera frames (arrow_overlap_k on the object), and those factors were
    computed for the old radial() boat positions (C1 moves the boats).
This script replaces that screen factor with a WORLD one: heads whose 3D cones come closer than a
world pad while both are visible get one constant factor (kit tie rule: within 1.25x shrink together,
a clearly smaller head gives way alone), floor = 11 px base at the tray's calibration (186 px/unit),
pad = 3.3 px at the same calibration. Mesh scaled about its apex: tip fixed. Nothing else changes.
Camera is read only for the report (px floors per sampled frame), never for a size.

Run AFTER C1 (Unit 3) / C1b+C2+C3 (Unit 4), one slot session:
  A_SAVE=<new>.blend blender -b <in>.blend -t 2 --python c4_u34_tray_arrow_world.py -- --unit u3|u4
Saves only if every assert passes; refuses to overwrite the input or a delivered file."""
import bpy, sys, os, json, time, numpy as np
from pathlib import Path
from mathutils import Vector
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import arrow_world_core as C

PPU = 186.0                       # kit labels.REFERENCE_PX_PER_UNIT (Unit 3 tray calibration)
PAD = 3.3 / PPU                   # kit TRAY_TOUCH_PAD_PX as world units
FLOOR_R = 0.5 * 11.0 / PPU        # 11 px base at calibration -> world base radius
EQUAL = 1.25
STEP = 6


def cone_dims(o):
    zs = [v.co.z for v in o.data.vertices]
    r = max((v.co.x ** 2 + v.co.y ** 2) ** 0.5 for v in o.data.vertices)
    return max(zs), min(zs), r


def main():
    t0 = time.time()
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    unit = argv[argv.index('--unit') + 1]
    out = os.environ.get('A_SAVE'); src = bpy.data.filepath
    assert out and os.path.abspath(out) != os.path.abspath(src), 'set A_SAVE to a new file'
    assert '/deliver/' not in out and 'v4c.blend' not in out and 'Picture-03-Ravi-v5.blend' not in out
    sc = bpy.context.scene
    heads = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Arrowhead')]
    assert heads, 'no tray heads'
    for h in heads:
        if h.data.users > 1:
            h.data = h.data.copy()
    k_old = {h.name: float(h.get('arrow_overlap_k', 1.0)) for h in heads}
    zmax0 = {h.name: cone_dims(h)[0] for h in heads}
    verts0 = {h.name: np.array([v.co[:] for v in h.data.vertices]) for h in heads}
    fr = list(range(sc.frame_start, sc.frame_end + 1, STEP))
    cam = sc.camera; F = sc.render.resolution_x * cam.data.lens / cam.data.sensor_width
    # world apex/base/r of the UNSHRUNK cone per sampled frame (k_old removed), + visibility
    n = len(fr); A = {}; B = {}; R = {}; V = {}
    px_rows = {h.name: [] for h in heads}
    for i, f in enumerate(fr):
        sc.frame_set(f)
        cm = cam.matrix_world; cpos = cm.translation; cz = cm.to_3x3().col[2]
        for h in heads:
            zmax, zmin, r = cone_dims(h)
            ko = k_old[h.name]
            L = (zmax - zmin) / ko; r = r / ko                       # unshrunk mesh dims
            m = h.matrix_world; s = m.to_3x3().col[0].length
            a = m @ Vector((0, 0, zmax)); b = m @ Vector((0, 0, zmax - L))
            vis = s > 1e-4 and not h.hide_render
            A.setdefault(h.name, np.zeros((n, 3)))[i] = a[:]
            B.setdefault(h.name, np.zeros((n, 3)))[i] = b[:]
            R.setdefault(h.name, np.zeros(n))[i] = r * s
            V.setdefault(h.name, np.zeros(n, bool))[i] = vis
            if vis:
                da = (cpos - a).dot(cz); db = (cpos - b).dot(cz)
                if da > 0 and db > 0:
                    pa = np.array([(a - cpos).dot(cm.to_3x3().col[0]) / da, (a - cpos).dot(cm.to_3x3().col[1]) / da]) * F
                    pb = np.array([(b - cpos).dot(cm.to_3x3().col[0]) / db, (b - cpos).dot(cm.to_3x3().col[1]) / db]) * F
                    px_rows[h.name].append((f, float(np.linalg.norm(pa - pb)), float(2 * r * s * F / db)))
    names = [h.name for h in heads]
    kf = {nm: 1.0 for nm in names}; unresolved = []
    def gap(i, j, ki, kj, both):
        ai, aj = A[i][both], A[j][both]
        bi = ai + (B[i][both] - ai) * ki; bj = aj + (B[j][both] - aj) * kj
        return C.seg_dist(ai, bi, aj, bj) - (R[i][both] * ki + R[j][both] * kj) - PAD
    for _ in range(4):
        for x, i in enumerate(names):
            for j in names[x + 1:]:
                both = V[i] & V[j]
                if not both.any() or gap(i, j, kf[i], kf[j], both).min() >= 0:
                    continue
                ri, rj = np.median(R[i][both]) * kf[i], np.median(R[j][both]) * kf[j]
                together = max(ri, rj) / max(1e-12, min(ri, rj)) < EQUAL
                movers = [i, j] if together else [i if ri < rj else j]
                lo, hi = 0.0, 1.0
                for _b in range(30):
                    mid = 0.5 * (lo + hi)
                    kk = {nm: kf[nm] * (mid if nm in movers else 1.0) for nm in (i, j)}
                    if gap(i, j, kk[i], kk[j], both).min() >= 0: lo = mid
                    else: hi = mid
                floor = max(FLOOR_R / max(1e-12, np.median(R[nm][V[nm]]) * kf[nm]) for nm in movers)
                k = max(lo, floor)
                for nm in movers: kf[nm] *= k
                if k > lo + 1e-9: unresolved.append([i, j, round(float(k), 3)])
    # apply: mesh scaled about apex from k_old to k_new
    changed = []
    for h in heads:
        ratio = kf[h.name] / k_old[h.name]
        if abs(ratio - 1) < 1e-6:
            continue
        zmax = zmax0[h.name]
        for v in h.data.vertices:
            v.co = Vector((0, 0, zmax)) + (v.co - Vector((0, 0, zmax))) * ratio
        h.data.update()
        h['arrow_overlap_k'] = round(kf[h.name], 4)
        h['arrow_world'] = 'tray world overlap k %.4f (was screen k %.4f)' % (kf[h.name], k_old[h.name])
        changed.append(h.name)
    # asserts: apex fixed, pure scale about apex, no keys touched
    for h in heads:
        v1 = np.array([v.co[:] for v in h.data.vertices]); v0 = verts0[h.name]
        ap = np.array([0, 0, zmax0[h.name]])
        assert abs(cone_dims(h)[0] - zmax0[h.name]) <= 1e-6, f'{h.name}: tip moved'
        ratio = kf[h.name] / k_old[h.name] if h.name in changed else 1.0
        assert np.abs((v1 - ap) - (v0 - ap) * ratio).max() <= 1e-6, f'{h.name}: not a scale about the tip'
    # windows that change = sampled frames where a changed head is visible (+-STEP)
    mask = np.zeros(n, bool)
    for nm in changed: mask |= V[nm]
    win = [[max(sc.frame_start, a - STEP), min(sc.frame_end, b + STEP)] for a, b in C.spans(mask, fr)]
    flags = {}
    for nm, rows in px_rows.items():
        small = [f for f, vl, bw in rows if max(vl, bw) * kf[nm] < 14.0]
        if small: flags[nm] = dict(under_14px=C.spans(np.isin(fr, small), fr))
    rep = dict(job='C4-' + unit, unit=unit, src=src, out=out, heads=len(heads), changed=changed,
               k_old={k: v for k, v in k_old.items() if v != 1.0}, k_new={k: round(v, 4) for k, v in kf.items() if v != 1.0},
               unresolved_at_floor=unresolved, changed_frames=win, flags_under_14px=flags,
               note='px flags = unshrunk screen size x k_new (sampled every %d frames)' % STEP,
               seconds=round(time.time() - t0, 1), PASS=True)
    sc['arrow_world'] = 'C4 tray world overlap factors'
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
    (HERE / 'reports').mkdir(exist_ok=True)
    (HERE / 'reports' / f'C4-{unit}.json').write_text(json.dumps(rep, indent=1, default=float))
    print('C4 REPORT', json.dumps(rep, default=float))


if __name__ == '__main__':
    main()
