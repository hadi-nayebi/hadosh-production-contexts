"""A09, Unit 5: the two memory prints ('Memory 01 • the tray', 'Memory 02 • speed'), their film rails and the
ink underlines drawn on them get a real world spot.

Old (memory.py:60-70 photo()/strip(), stage.py:145-160 screen()/face()/inkline()): every part is re-placed each
frame at a pixel position z units in front of the lens (print z=43 / 16, underlines z=1.10), so it rides the camera.
New: each print group is built once with the camera frozen at its main key f_ref (print_world_core.frozen):
M_new(f) = Cam(f_ref) @ inv(Cam(f)) @ M_old(f). The authored motion relative to that frozen view (grow from a dot,
the 'retreat' slide and shrink) stays as a world path; nothing reads the camera per frame. The underlines move back
along their own rays onto the print face (0.995 x print depth, scaled about the f_ref eye: same pixels at f_ref), so
they stay on the print when the camera moves. Sizes are untouched except that depth factor. Image datablocks
(B033/B040 plates; J44's B040 swap happens later in g3) are hashed before and after and must not change.

Run (inside the render slot; any v7 file, after A00):
  A_SAVE=<out>.blend blender -b unit5-ravi-v2/project/Direction-05-Ravi-v7-base-3236.blend -t 2 --python a09_u5_prints_world.py
Env A09_REF_1 / A09_REF_2 override f_ref per print. Saves only on PASS; never overwrites the input or an existing file.
"""
import bpy, os, sys, json, time, hashlib
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import print_world_core as pw
import bpy_tracks as bt
import world_geom as wg

T0 = time.time()
out = os.environ.get('A_SAVE'); assert out, 'set A_SAVE'
out = os.path.abspath(out)
assert out != os.path.abspath(bpy.data.filepath), 'refusing to overwrite the input scene'
assert not os.path.exists(out), f'refusing to overwrite existing {out}'
assert '/deliver/' not in out
sc = bpy.context.scene
fr = bt.frames()

def img_hashes():
    return {im.name: hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images
            if im.packed_file and ('exposure' in im.name.lower() or 'B033' in im.name or 'B040' in im.name)}
hash_before = img_hashes()

GROUPS = {1: ('Memory 01', 'Print accent'), 2: ('Memory 02', 'Print example')}
cl, cq, F = bt.cam_track(fr)
def mat(l, q, s):
    M = np.eye(4); R = np.array(wg_quat_to_mat(q)); M[:3, :3] = R * np.asarray(s)[None, :]; M[:3, 3] = l; return M
def wg_quat_to_mat(q):
    w, x, y, z = q / np.linalg.norm(q)
    return [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]
CAMS = [mat(cl[i], cq[i], (1, 1, 1)) for i in range(len(fr))]

report = dict(job='A09', scene=bpy.data.filepath, out=out, groups={})
for g, (plate_prefix, line_prefix) in GROUPS.items():
    plate = bt.ob(next(o.name for o in bpy.data.objects if o.name.startswith(plate_prefix) and o.get('plate')))
    members = [bt.ob(o.name) for o in bpy.data.objects if o.name.startswith(plate_prefix) or o.name.startswith(line_prefix)]
    lines = [o for o in members if o.name.startswith(line_prefix)]
    tp = bt.read_all(plate, fr); vp = bt.visible(tp)
    assert vp.any(), f'{plate.name} never visible'
    # main key: full-opacity plate, longest camera-still run, its middle frame
    amax = tp['color'][vp, 3].max(); smax = tp['scale'][vp].min(1).max()
    ok = vp & (tp['color'][:, 3] >= amax * 0.98) & (tp['scale'].min(1) >= smax * 0.98)
    best, cur = [], []
    for i in np.flatnonzero(ok):
        if cur and i == cur[-1] + 1 and pw.same_pose(CAMS[i], CAMS[cur[-1]]): cur.append(i)
        else: cur = [i]
        if len(cur) > len(best): best = list(cur)
    iref = best[len(best) // 2]
    if os.getenv(f'A09_REF_{g}'): iref = int(np.flatnonzero(fr == int(os.environ[f'A09_REF_{g}']))[0])
    Cref = CAMS[iref]; eye = Cref[:3, 3]; fwd = -Cref[:3, 2]
    Mp_ref = mat(tp['location'][iref], tp['rotation_quaternion'][iref], tp['scale'][iref])
    zp = float((Mp_ref[:3, 3] - eye) @ fwd)
    # old pixels of the plate centre and corner at f_ref (identity assert)
    corner_local = np.array([640., 360., 0., 1.])
    def px(M, C): return pw.project(C, (M @ corner_local)[:3], F)[0], pw.project(C, M[:3, 3], F)[0]
    px_old = px(Mp_ref, Cref)
    grep = dict(plate=plate.name, f_ref=int(fr[iref]), plate_depth=zp, members=len(members), lines={})
    vis_any = np.zeros(len(fr), bool); moved_frames = []
    for o in members:
        tr = bt.read_all(o, fr); v = bt.visible(tr); vis_any |= v
        if not v.any(): continue
        s_push = 1.0
        if o in lines:
            iv = iref if v[iref] else int(np.flatnonzero(v)[np.argmin(np.abs(np.flatnonzero(v) - iref))])
            Ml = mat(tr['location'][iv], tr['rotation_quaternion'][iv], tr['scale'][iv])
            zl = float((Ml[:3, 3] - eye) @ fwd); s_push = 0.995 * zp / zl
            assert 1.0 < s_push < 200, (o.name, s_push)
            grep['lines'][o.name] = dict(old_depth=zl, new_depth=zl * s_push, scale=s_push)
        newl = tr['location'].copy(); newq = tr['rotation_quaternion'].copy(); news = tr['scale'].copy()
        idx = np.flatnonzero(v)
        for i in idx:
            Mo = mat(tr['location'][i], tr['rotation_quaternion'][i], tr['scale'][i])
            Mn = pw.scale_about(pw.frozen(Cref, CAMS[i], Mo), eye, s_push)
            l, R, s = pw.decompose(Mn)
            newl[i] = l; newq[i] = wg.mat_to_quat(R); news[i] = s
        # hidden frames hold the nearest visible frame's new transform (scale stays hidden)
        for i in np.flatnonzero(~v):
            j = idx[np.argmin(np.abs(idx - i))]; newl[i] = newl[j]; newq[i] = newq[j]
            news[i] = tr['scale'][i] * s_push
        # keep quaternion sign continuous
        for i in range(1, len(newq)):
            if newq[i] @ newq[i - 1] < 0: newq[i] *= -1
        bt.write(o, 'location', fr, newl); bt.write(o, 'rotation_quaternion', fr, newq); bt.write(o, 'scale', fr, news)
        # ---- asserts on the written keys ----
        tw = bt.read_all(o, fr)
        Mw = [mat(tw['location'][i], tw['rotation_quaternion'][i], tw['scale'][i]) for i in idx]
        Mo = [mat(tr['location'][i], tr['rotation_quaternion'][i], tr['scale'][i]) for i in idx]
        Cs = [CAMS[i] for i in idx]
        # 1) authored-still runs (old camera-relative transform constant) are world-constant now
        rel = [pw.inv(c) @ m for c, m in zip(Cs, Mo)]
        for a in range(1, len(idx)):
            if idx[a] == idx[a - 1] + 1 and pw.same_pose(rel[a], rel[a - 1], 1e-7):
                assert pw.same_pose(Mw[a], Mw[a - 1], 1e-5), (o.name, 'moves in the world while authored still', int(fr[idx[a]]))
        # 2) no longer riding the camera wherever the camera moves
        if pw.camera_moves(Cs):
            assert not pw.rides_camera(Cs, Mw), (o.name, 'still rides the camera')
        # 3) f_ref pixels unchanged
        if v[iref]:
            a = int(np.flatnonzero(idx == iref)[0])
            for p_old, p_new in zip(px(Mo[a], Cref), px(Mw[a], Cref)):
                e = float(np.abs(p_old - p_new).max()); assert e <= 0.01, (o.name, 'f_ref pixel moved', e)
        moved_frames += [int(fr[i]) for i in idx if not pw.same_pose(CAMS[i], Cref)]
    grep['visible'] = pw.runs([int(f) for f in fr[vis_any]])
    grep['changed_frames'] = pw.runs(sorted(set(moved_frames)))
    grep['changed_count'] = len(set(moved_frames))
    grep['camera_moves_while_visible'] = bool(moved_frames)
    report['groups'][g] = grep

assert img_hashes() == hash_before, 'print images changed (J44 B040 swap must stay intact)'
allc = sorted({f for g in report['groups'].values() for a, b in g['changed_frames'] for f in range(a, b + 1)})
report.update(changed_frames=pw.runs(allc), changed_count=len(allc), images=sorted(hash_before),
              inside_R0_reuse=[r for r in pw.runs(allc) if r[0] <= 1457], seconds=round(time.time() - T0, 1), verdict='PASS')
(HERE / 'reports').mkdir(exist_ok=True)
(HERE / 'reports' / 'A09.json').write_text(json.dumps(report, indent=1, default=float))
print('A09 REPORT', json.dumps(report, default=float))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('A09 SAVED', out)
