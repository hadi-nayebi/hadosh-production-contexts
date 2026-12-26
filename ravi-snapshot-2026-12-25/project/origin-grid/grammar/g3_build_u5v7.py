"""GG3/GG5 Unit 5 v7 grid grammar build (Hadi 12:09/12:14/12:14:57; PACING-TWO-WAY.md).
blender -b Direction-05-Ravi-v7-base.blend -P g3_build_u5v7.py -- OUT.blend LOG.json
Base = v6 time-mapped to 3236 frames (u5_timemap.py + u5-timemap-v7.json), all old grid objects removed.
Adds: local grids (A1, A2, B', landed map grid), common-origin grids (C1, C2, C3), dashed straight lines for the
two-way handover, the glow run on "straight lines from the distant origin". Frames are NEW (v7) frames.
J46 prep (Dec 24): fast bake (progress every 50 frames); landed floor 0.108; landed segment carries
dashed axes (join pop fix); C3 dissolve starts 10 f earlier (edge-on sliver in J01b f2935-45 proof
frames). Bake timeout sized from measured rate, printed at start.
J57 grid stability (Hadi Dec 24 15:02/15:04; origin-grid/stability/FIX-SPEC.md): every grid is a
world-fixed 3D object at its origin, axes g.AX, only the camera moves. Local frame = O/g.AX/L;
common frame = FAR/g.AX, identical for C1/C2/C3 (no camera axes, no 35 deg tilt); event B origin =
the local origin O (J64; no camera reference); the old screen-pinned landed frame
is gone -- the landed grid is the local frame grid at O, same transform Unit 6
#14 is rebuilt to (J57c). Numeric asserts below prove it before any bake.
J50 re-time (Dec 24): final audio is 3236 f (J49: 149 f line slot, PACING-v2 gaps). Event frames
re-derived from the proven A/B two-way timing (ab/ab_twoway.py, 151 f slot -> post-slot frames -2)
and the J01b look-back proof (common 2841, dissolve 2948-2992, local 2944 in proof frames;
+131 offset, G6 warp) instead of the superseded long-pause timing. Mapping in NOTES-GG7.md (J50).
"""
import sys, json, math, time, os
from pathlib import Path
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
from mathutils import Vector, Matrix
import grid_prep as gp
import u5geom as g
og = gp.og
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); LOG = Path(argv[1])
sc = bpy.context.scene
t0 = time.time(); log = {}

# ---- J46: bake timeout from the measured rate (J45: ~950-1150 computed frames at 1.9 s/frame).
# The runner wraps this script in `timeout $BAKE_TIMEOUT_S`; progress lines every 50 frames let it
# re-size from the live rate. Never a fixed guess (Hadi 13:46 root-cause rule).
BAKE_FRAMES = int(os.environ.get('BAKE_FRAMES', '1150'))
BAKE_S_PER_FRAME = float(os.environ.get('BAKE_S_PER_FRAME', '1.9'))
BAKE_TIMEOUT_S = og.bake_timeout(BAKE_FRAMES, BAKE_S_PER_FRAME, 1.5)
log['bake_timeout'] = dict(frames=BAKE_FRAMES, s_per_frame=BAKE_S_PER_FRAME, timeout_s=BAKE_TIMEOUT_S)
print('BAKE_TIMEOUT_S %.0f (frames %d x %.2f s/frame x 1.5)' % (BAKE_TIMEOUT_S, BAKE_FRAMES, BAKE_S_PER_FRAME), flush=True)

# ---- J44: photo 02 print = Unit 4 v4c re-exposure (edge-fade/steady-contrast scene, f697).
# Same mechanism as origin-grid/build-final/swap_b040.py: packed image swapped in-session,
# name kept so every user follows. Cards pixel-identical to v3 print -> underlines unchanged.
import hashlib
_b040_png = os.environ.get('B040_PNG',
    '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/photos/B040-exposure-v4c.png')
_b040_sha = os.environ.get('B040_SHA', 'ffe08bea2804972a08f6b8e6348c024bdf5ed201a22230a63e79427338ea1598')  # U5-grid: final = U4 v5 re-exposure (ca8f69be...)
assert hashlib.sha256(open(_b040_png, 'rb').read()).hexdigest() == _b040_sha, _b040_png
_old = bpy.data.images.get('B040-exposure.png')
assert _old is not None, [im.name for im in bpy.data.images if 'B040' in im.name]
_new = bpy.data.images.load(_b040_png, check_existing=False); _new.pack()
_old.user_remap(_new); _name = _old.name; bpy.data.images.remove(_old); _new.name = _name
assert _new.packed_file.data == open(_b040_png, 'rb').read()
assert tuple(_new.size) == (1280, 720), tuple(_new.size)
log['b040_print'] = dict(png=_b040_png, sha256=_b040_sha, size=list(_new.size))
print('B040 SWAPPED (J44)', _name, _b040_sha[:16], list(_new.size))

# ---- word map old -> new (voice inserts, PACING-TWO-WAY.md)
CUTS = [(1647, 95), (1706, 9), (1774, 8), (1855, 10), (1982, 9), (2944, 10)]  # J50: G1 slot +95, G2..G6 PACING-v2; total +141 = 3236
def nf(f):
    return f + sum(d for c, d in CUTS if f >= c)
# A00r: the voice timing is ab/words-u5-v7.json (3236 f, = old words through CUTS); the old copy in
# grammar/words-u5-v7.json was the stale 3330 version and is no longer written or read.
words = json.load(open('/home/hatch/workspace/projects/section-zero-blender/origin-grid/timing/words-u5.json'))
W7 = json.load(open('/home/hatch/workspace/projects/section-zero-blender/origin-grid/grammar/ab/words-u5-v7.json'))
assert len(W7) == len(words) and all(nf(x['f0']) == y['f0'] and nf(x['f1']) == y['f1'] for x, y in zip(words, W7)), \
    'ab/words-u5-v7.json does not match the CUTS voice map'
assert max(x['f1'] for x in W7) <= 3236, 'words file is not the 3236 version'
# A00r: frame windows derived on the FIXED A00c timemap + fixed-base camera (stability/derive_u5_windows.py,
# run by the A00-cam queue step). Required: the old hand numbers came from the sagged map.
U5_WINDOWS = os.environ.get('U5_WINDOWS',
    '/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/u5-windows-v7fixed.json')
WIN = json.load(open(U5_WINDOWS))
assert WIN.get('result') == 'PASS' and WIN.get('source_cam') == 'u5-camera-v7fixed.json', (U5_WINDOWS, WIN.get('result'), WIN.get('source_cam'))
log['u5_windows'] = dict(path=U5_WINDOWS, **{k: WIN[k] for k in ('B_ARRIVE', 'C1', 'C2', 'DASH_IN', 'DASH_OUT')})
print('U5 WINDOWS (A00r)', json.dumps(log['u5_windows']), flush=True)
def word_at(txt, near):
    c = [x for x in W7 if txt.lower() in x['w'].lower()]
    return min(c, key=lambda x: abs(x['f0'] - near))

# ---- geometry
L = g.median_len(g.O); O = g.W(g.O); FARw = g.W(g.FAR)
hearth = sc.objects['Distant | hearth']
def ctr(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
# J64 (Hadi 15:18/15:21, world-space rule): event B origin = the local origin O, a scene point,
# never read from the camera. Base direction.py joint(t) returns O for LOCAL<=t<=RETURN
# (56.27-61.5 s = v7 f1785-1958 on the A00c map via u5-timemap-v7.json); B (f1744-2019) is the bend AT the local
# origin, so its grid belongs to O. The old J57 value was fork_from_hearth() at the f1744 camera.
B_APPEAR = 1744
B_ARRIVE = int(WIN['B_ARRIVE'])   # A11 rule on the fixed map: joint reaches O (t=LOCAL 56.27 s -> 1784.1, up = 1785)
assert B_APPEAR < B_ARRIVE < 2019
B_ORIGIN = O.copy()
log['L'] = L; log['O'] = list(O); log['FAR'] = list(FARw)
log['b_origin'] = dict(frame=B_APPEAR, origin=list(B_ORIGIN), source='O (J64, world point)')
print('B ORIGIN = O (J64)', list(B_ORIGIN), flush=True)

# ---- J57: landed grid = the local frame grid (origin O, axes g.AX, world L). The old landed spec
# was a Unit 6 screen frame pinned before the lens (0.156 u off O, axes skewed 41 deg, J56); it and
# its screen-frame JSON are removed entirely. Unit 6 #14 is rebuilt at this same O/g.AX transform
# (J57c) so the 5->6 join shares one world transform, never a screen-position match.
# Floor 0.108 kept (J46): one constant cap for the continuous landed -> Unit 6 #14 event.
LANDED_FLOOR = float(os.environ.get('LANDED_FLOOR', '0.108'))
log['landed_frame'] = dict(origin=list(O), L=L, floor=LANDED_FLOOR)

# ---- J57 grid stability asserts (Hadi Dec 24 15:02/15:04; origin-grid/stability/FIX-SPEC.md).
# Every grid is a real 3D object at its origin in world space with fixed axes; only the camera
# moves. These asserts run before any bake and fail the build on camera-derived or drifting specs.
def _angle_deg(u, v):
    return math.degrees(math.acos(max(-1., min(1., u.normalized().dot(v.normalized())))))

def _angle_deg64(u, v):
    """double-precision angle (mathutils is float32; acos of a dot near 1 alone loses ~0.02 deg)."""
    import numpy as _np
    a = _np.array(tuple(u), dtype=float); b = _np.array(tuple(v), dtype=float)
    return math.degrees(math.atan2(_np.linalg.norm(_np.cross(a, b)), float(a @ b)))

def check_grid_stability(local_specs, common_specs):
    """Numeric proof, not eyeballing: spec constant every frame, axes 90+-0.1 deg,
    common vs local matching axes <=0.5 deg, local centre-to-O <=1e-4, one common frame."""
    worst_orth = worst_match = worst_centre = 0.; frames_checked = 0
    for s in local_specs + common_specs:
        assert not callable(s.origin), (s.name, 'origin is a callable (camera-derived?)')
        assert not callable(s.axes), (s.name, 'axes are a callable (camera-derived?)')
        o0, a0 = s.at(s.appear)
        for f in range(s.appear, s.leave + 1):   # per-frame: no key/spec drift
            o, a = s.at(f); frames_checked += 1
            assert (o - o0).length == 0., (s.name, f, 'origin drift', list(o), list(o0))
            for i in range(3):
                assert (a[i] - a0[i]).length == 0., (s.name, f, 'axis drift', i)
        for i in range(3):
            for j in range(i + 1, 3):
                dev = abs(_angle_deg(a0[i], a0[j]) - 90.); worst_orth = max(worst_orth, dev)
                assert dev <= 0.1, (s.name, i, j, 'axes not 90+-0.1 deg', dev)
    for c in common_specs:   # C1/C2/C3 (and the ab commons): one identical world frame
        assert (c.origin - common_specs[0].origin).length == 0., (c.name, 'common origin differs')
        for i in range(3):
            assert (c.axes[i] - common_specs[0].axes[i]).length == 0., (c.name, 'common axis differs', i)
        for s in local_specs:
            for i in range(3):
                ang = _angle_deg(c.axes[i], s.axes[i]); worst_match = max(worst_match, ang)
                assert ang <= 0.5, (c.name, s.name, i, 'common vs local axis >0.5 deg', ang)
    for s in local_specs:    # every local grid, event B included (J64), sits exactly on O
        d = (s.origin - O).length; worst_centre = max(worst_centre, d)
        assert d <= 1e-4, (s.name, 'local centre-to-O >1e-4', d, list(s.origin), list(O))
    out = dict(frames_checked=frames_checked, worst_orth_dev_deg=worst_orth,
               worst_common_vs_local_deg=worst_match, worst_local_centre_to_O=worst_centre,
               common_origin=list(common_specs[0].origin), local_origin=list(O))
    print('GRID STABILITY OK (J57)', json.dumps(out), flush=True)
    return out

LABELS = og.LABEL_PATTERNS + ('Name •',)
rects = lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS)
floor = lambda f: gp.onscreen_floor(sc)

KC = float(os.environ.get('KC', '0.30'))      # common grid size as a fraction of |FAR-O|
KB = float(os.environ.get('KB', '0.425'))     # B' local size (as delivered B)
DIST = (O - FARw).length
LC = DIST * KC
# J57: common axes are g.AX, the same world axes as the local frame (shared, no tilt, no camera).
# C1/C2/C3 below are one identical frame at FAR; only their timings differ.

w_or = word_at('or', 1588); w_local = word_at('local', 1769); w_three = word_at('three', 1952)
w_need = word_at('need', 2080); w_way = word_at('way', 2254); w_back = word_at('back', 2993)
log['anchor_words'] = dict(or_=w_or, local=w_local, three=w_three, need=w_need, way=w_way, back=w_back)

# ---- A12 (Hadi 15:02 grid stability + FIX-SPEC: never an edge-on sliver; view of every grid >= 15 deg off its
# plane). A1/A2 stay world-fixed at O with the real axes g.AX (no camera move, no tilt, no plane swap: the
# narration's plane is size x history = the XY plane; XZ faces the camera at f339-537 but is not that plane).
# The fix is per-grid event timing (allowed: Hadi 11:55), derived from the fixed-base camera dump:
#   A1 opens on "together (they gave each word a direction)" - the two axes become the plane - while the camera
#      looks down at 63.8 deg; it dissolves when the camera starts lowering to the side view (first camera move
#      after the word) and is gone at the last frame still >= 15 deg. The side view for "speed its own axis ...
#      above the plane" (camera at 8.0 deg, f339-537) shows no grid: there it could only be a sliver.
#   A2 opens at the first frame >= 15 deg as the camera rises (f748, on "But what makes them all boats?") and
#      keeps its leave 880 and quiet range.
# Old spans A1 303-537 / A2 694-880 were edge-on 8.0 deg for 203 / 54 frames.
CAM_DUMP = os.environ.get('U5_CAM_DUMP',
    '/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/u5-camera-v7fixed.json')
assert Path(CAM_DUMP).name == WIN['source_cam'], (CAM_DUMP, WIN['source_cam'])
_CAM = json.load(open(CAM_DUMP))['frames']
_NZ = Vector(g.AX[2]).normalized()
def _cam_mat(f): return _CAM[str(f)]
def _cam_pos(f):
    m = _cam_mat(f); return Vector((m[0][3], m[1][3], m[2][3]))
def edge_on_deg(f):
    """Angle between the view ray to O and the local XY plane (as check_camera.py measures it)."""
    r = (O - _cam_pos(f)).normalized()
    return math.degrees(math.asin(min(1., abs(r.dot(_NZ)))))
def _cam_moves(f):
    a, b = _cam_mat(f), _cam_mat(f - 1)
    return max(abs(a[i][j] - b[i][j]) for i in range(3) for j in range(4)) > 1e-6
EDGE_MIN = 15.0
w_together = word_at('together', 186)
A1_APPEAR = w_together['f0']
A1_EXIT0 = next(f for f in range(A1_APPEAR + 1, 1000) if _cam_moves(f))
A1_LEAVE = max(f for f in range(A1_APPEAR, 1000) if all(edge_on_deg(k) >= EDGE_MIN for k in range(A1_APPEAR, f + 1)))
assert A1_APPEAR + 36 < A1_EXIT0 < A1_LEAVE, ('A1 timing', A1_APPEAR, A1_EXIT0, A1_LEAVE)
_a1_exit = A1_LEAVE - A1_EXIT0
A1_THIN = round(_a1_exit * 18 / 42); A1_RETRACT = _a1_exit - A1_THIN      # kit default thin:retract ratio
A2_APPEAR = next(f for f in range(694, 880) if edge_on_deg(f) >= EDGE_MIN)
A2_LEAVE = 880
def check_edge_on(specs):
    out = {}
    for s in specs:
        vals = [(edge_on_deg(f), f) for f in range(s.appear, s.leave + 1)]
        mn = min(vals)
        assert mn[0] >= EDGE_MIN, (s.name, 'edge-on below 15 deg (sliver)', round(mn[0], 2), 'at f', mn[1])
        out[s.name] = dict(appear=s.appear, exit0=s.exit0, leave=s.leave, edge_min_deg=round(mn[0], 2), at=mn[1])
    print('A12 EDGE-ON OK', json.dumps(out), flush=True)
    return out

LOCAL = [
    og.Spec(O, g.AX, L, appear=A1_APPEAR, pulse_word=None, leave=A1_LEAVE, exit_thin=A1_THIN,
            exit_retract=A1_RETRACT, z_axis=False, name='U5 A1'),
    og.Spec(O, g.AX, L, appear=A2_APPEAR, pulse_word=None, leave=A2_LEAVE, z_axis=False, quiet=[(772, 833)], name='U5 A2'),
    # A11: the "local" pulse peaks when the branch point actually ARRIVES at O, not on the word.
    # joint(t) (base direction.py) reaches O at t=LOCAL=56.27 s = old f1689.1 = v7 f1788.8 (timemap);
    # measured on the existing camera: point 0.010 u from O at f1769, 0.001 u at f1784, 0 at f1788.
    # A00r: on the fixed map the joint reaches O at f1784.1 -> B_ARRIVE 1785, during "origin." (f1774-1785):
    # bend starts on "Or", lands on "origin." (A00c: the old 4 f lag was the timemap sag). Declared word "local".
    og.Spec(B_ORIGIN, g.AX, L * KB, appear=B_APPEAR,
            pulses=[dict(word=w_local['f0'], peak_after_word=B_ARRIVE - w_local['f0'])],
            pulse_word=None, leave=2019, name='U5 B local bend'),
    # J57: landed grid on the local frame (O/g.AX/L), cap='frame' + constant floor 0.108 as before.
    og.Spec(O, g.AX, L, appear=3075, pulse_word=None, leave=3331, z_axis=False,
            cap='frame', name='U5 landed map'),
]
COMMON = [
    # J64: C1 opens once the f1399-1457 88 deg camera turn has reached the side pose (CAMERA-J57b.md).
    # A14 (grid grammar: sliding to local, the distant grid dissolves): the bend slide starts f1612 and
    # carries FAR out of the left of frame (grid disc in frame 66% f1612, 21% f1644, 15% f1647, 0 f1656,
    # existing camera, A13). Old leave 1869 exited fully off screen and overlapped the dash fade
    # 1819-1869. Exit now runs WITH the slide while the grid is still in frame: exit0 1612,
    # thin 16 + retract 22 (default 18:24 ratio), gone at exit0+38 (A00r: frames from derive_u5_windows.py).
    # A00r: frames now derived (derive_u5_windows.py): appear = first frame after the pre-line camera turn with
    # edge-on >= 15 deg; exit0 = camera slide start; leave = exit0 + 16 + 22; C2 = same base content as J57's C2.
    og.Spec(FARw, g.AX, LC, appear=int(WIN['C1']['appear']), pulse_word=None, leave=int(WIN['C1']['leave']),
            exit_thin=int(WIN['C1']['exit_thin']), exit_retract=int(WIN['C1']['exit_retract']),
            role='common', name='U5 C1 common'),
    og.Spec(FARw, g.AX, LC, appear=int(WIN['C2']['appear']), pulse_word=None, leave=int(WIN['C2']['leave']),
            role='common', name='U5 C2 common'),
    # J46/J50: dissolve starts 10 f earlier than the J01b proof (proof dissolve 2948-2992 = 44 f ->
    # new 3079-3123; exit 54 f: thin 23 + retract 31, exit0 3069, leave 3123) so the grid is gone
    # before it goes edge-on (J01b sliver f2935-45 proof frames).
    og.Spec(FARw, g.AX, LC, appear=2972, pulse_word=None, leave=3123, exit_thin=23, exit_retract=31,
            role='common', name='U5 C3 common'),
]
log['specs'] = [dict(name=s.name, role=s.role, appear=s.appear, full=s.full_at, exit0=s.exit0, leave=s.leave,
                     pulses=[p['word'] for p in s.pulses], L=s.L, origin=list(s.origin), notes=s.notes)
                for s in LOCAL + COMMON]
log['grid_stability'] = check_grid_stability(LOCAL, COMMON)   # J57: fails the build before any bake
log['a12_edge_on'] = check_edge_on(LOCAL[:2])   # A12: A1/A2 never an edge-on sliver (before any bake)

# ---- G5 (U5-grid, Dec 24 16:50): look-back camera from camera-lookback-v7fixed.json (J57b path re-derived on the
# A00c fixed-base camera; check_camera.py PASS: C3 rotation <=10 deg, <=0.5 deg/frame, edge-on >=17.8 deg, landing exact).
# Applied BEFORE the bakes: grid widths/masks are projected through the camera. The scene camera is quaternion,
# CONSTANT-interpolated, keyed per frame (probe). Keys f2973-3235 are replaced; f2972 (hold pose S) and f3236 (landed
# pose = Unit 6 start) keep their exact existing keys, asserted equal to the path within 1e-5 u / 0.001 deg.
from mathutils import Quaternion
LOOKBACK = os.environ.get('U5_LOOKBACK',
    '/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/camera-lookback-v7fixed.json')
assert Path(LOOKBACK).name == 'camera-lookback-v7fixed.json', LOOKBACK
_LB = json.load(open(LOOKBACK)); _P = {int(k): v for k, v in _LB['path'].items()}
assert min(_P) == 2972 and max(_P) == 3236 and len(_P) == 265, (min(_P), max(_P), len(_P))
cam = sc.camera
assert cam.parent is None and not cam.constraints and cam.rotation_mode == 'QUATERNION', 'camera setup changed'
for _f in (2972, 3236):
    sc.frame_set(_f); _m = cam.matrix_world
    _pe = (_m.translation - Vector(_P[_f]['pos'])).length
    _ae = math.degrees(_m.to_quaternion().rotation_difference(Quaternion(_P[_f]['quat_wxyz'])).angle)
    assert _pe <= 1e-5 and _ae <= 1e-3, ('look-back path end does not meet the scene camera', _f, _pe, _ae)
_act = cam.animation_data.action
_removed = 0
for _fc in _act.fcurves:
    if _fc.data_path in ('location', 'rotation_quaternion'):
        for _k in sorted([k for k in _fc.keyframe_points if 2972 < k.co.x < 3236], key=lambda k: -k.co.x):
            _fc.keyframe_points.remove(_k); _removed += 1
sc.frame_set(2972); _qprev = cam.rotation_quaternion.copy()
for _f in range(2973, 3236):
    _q = Quaternion(_P[_f]['quat_wxyz']).normalized()
    if _q.dot(_qprev) < 0: _q.negate()          # sign continuity (CONSTANT keys, but keep the track clean)
    cam.location = Vector(_P[_f]['pos']); cam.rotation_quaternion = _q
    cam.keyframe_insert('location', frame=_f); cam.keyframe_insert('rotation_quaternion', frame=_f)
    _qprev = _q
for _fc in _act.fcurves:
    if _fc.data_path in ('location', 'rotation_quaternion'):
        for _k in _fc.keyframe_points:
            if 2972 < _k.co.x < 3236: _k.interpolation = 'CONSTANT'
_worst_p = _worst_a = 0.
for _f in range(2972, 3237):
    sc.frame_set(_f); _m = cam.matrix_world
    _worst_p = max(_worst_p, (_m.translation - Vector(_P[_f]['pos'])).length)
    _worst_a = max(_worst_a, math.degrees(_m.to_quaternion().rotation_difference(Quaternion(_P[_f]['quat_wxyz'])).angle))
assert _worst_p <= 1e-5 and _worst_a <= 1e-3, ('camera does not follow the look-back path', _worst_p, _worst_a)
log['g5_camera'] = dict(path=LOOKBACK, keys_removed=_removed, keyed=[2973, 3235], worst_pos=_worst_p, worst_deg=_worst_a)
print('G5 CAMERA OK', json.dumps(log['g5_camera']), flush=True)
# J46: per-spec floor by frame dispatch. The landed grid is the only local spec at f>=3075
# (A1/A2/B end by 2019), so this is exactly its constant 0.108 floor; a second bake call on the
# same prefix would clear the first call's keys (_bake_rows animation_data_clear), so the specs
# stay in one call.
floor_local = lambda f: LANDED_FLOOR if f >= 3075 else floor(f)

# ---- J46/J57: landed segment carries dashed axes matching Unit 6 f1 (join pop fix: U6 f1 has
# ~2,970 bright px of dashed scene axes at the hub that U5's last frame lacked). Clones of the scene's
# own axis pieces (mesh/material/colour per axis), re-laid along g.AX through O (J57: the local
# frame, not the old screen frame): 20 dashes per axis like Unit 6 (i=-10..9), span +-1.5 L,
# 55% duty, alpha 0.9 = Unit 6 axis alpha.
# G7a: no pixel-ratio thickness; the rod radius is the world constant shared with Unit 6.
_ax_coll = bpy.data.collections.new('Grammar landed axes'); sc.collection.children.link(_ax_coll)
# G7a: rod geometry comes from Unit 6's module (gf.axis_rods) so both sides of the 5->6 join are
# one world transform: same piece->axis map (Axis j i -> axes[j]), 20 dashes i=-10..9, span
# +-1.5 L, 55% duty, centre (i+.5)*step, radius gf.AX_RADIUS_L * L (fixed world constant).
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/v5-prep')
import u6_grid_frames as gf
_rods_by_axis = {0: [], 1: [], 2: []}
for _r in gf.axis_rods(O, g.AX, L):
    _rods_by_axis[_r[0]].append(_r)
assert all(len(v) == gf.AX_NDASH for v in _rods_by_axis.values()), 'rod count per axis'
NDAX, AX_SPAN, AX_DUTY, AX_ALPHA = gf.AX_NDASH, gf.AX_SPAN_L * L, gf.AX_DUTY, .9
AX_RADIUS = gf.AX_RADIUS_L * L
_ax_step = 2 * AX_SPAN / NDAX; _nax = 0
# Template state from each axis piece's brightest frame (at f3236 the pieces are off; scale/colour
# there may be a hidden state, not the axis look that must match Unit 6 f1).
_tpl_state = {}
for _f in range(1, 3237, 30):
    sc.frame_set(_f)
    for _tpl_name in ('Axis size + 0', 'Axis history + 0', 'Axis speed + 0'):
        _o = sc.objects.get(_tpl_name)
        if _o is not None and _o.color[3] > _tpl_state.get(_tpl_name, (-1,))[0]:
            _tpl_state[_tpl_name] = (_o.color[3], tuple(_o.scale), tuple(_o.color[:3]), _f)
sc.frame_set(3236)
for _tpl_name, _ai in (('Axis size + 0', 0), ('Axis history + 0', 1), ('Axis speed + 0', 2)):
    _tpl = sc.objects.get(_tpl_name)
    assert _tpl is not None and _tpl_name in _tpl_state, \
        (_tpl_name, [o.name for o in sc.objects if o.name.startswith('Axis ')][:8])
    _tpl_alpha, _tpl_scale, _tpl_rgb, _tpl_frame = _tpl_state[_tpl_name]
    _zs = [c[2] for c in _tpl.bound_box]; _zmin, _zmax = min(_zs), max(_zs)
    _rx = (max(c[0] for c in _tpl.bound_box) - min(c[0] for c in _tpl.bound_box)) / 2
    _ry = (max(c[1] for c in _tpl.bound_box) - min(c[1] for c in _tpl.bound_box)) / 2
    assert _zmax - _zmin > 1e-9 and _rx > 1e-9 and _ry > 1e-9, (_tpl_name, 'degenerate template bounds')
    for _j, _i, _centre, _adir, _dlen, _rad in _rods_by_axis[_ai]:
        _rot = Vector((0, 0, 1)).rotation_difference(_adir)
        _ob = bpy.data.objects.new('Landed axis %d %+d' % (_ai, _i), _tpl.data); _ax_coll.objects.link(_ob)
        _ob.rotation_mode = 'QUATERNION'; _ob.rotation_quaternion = _rot
        # G7a: fixed world radius gf.AX_RADIUS_L * L, identical to Unit 6 relay_axes (no template scale)
        _ob.scale = (_rad / _rx, _rad / _ry, _dlen / (_zmax - _zmin))
        _ob.location = _centre - (_rot @ Vector((0, 0, (_zmin + _zmax) / 2 * _ob.scale[2])))
        for _f, _a in ((3075, 0.), (3136, AX_ALPHA), (3236, AX_ALPHA)):  # fade with landed build (61 f)
            _ob.color = (*_tpl_rgb, _a); _ob.keyframe_insert('color', index=3, frame=_f)
        _nax += 1
# G7a assert: every landed rod sits on its Unit 6 world rod (centre, direction, length, radius).
bpy.context.view_layer.update()
_worst = 0.
for _j in range(3):
    for _jj, _i, _centre, _adir, _dlen, _rad in _rods_by_axis[_j]:
        _ob = sc.objects['Landed axis %d %+d' % (_j, _i)]
        _bb = [Vector(c) for c in _ob.bound_box]
        _p0 = _ob.matrix_world @ Vector((0, 0, min(c.z for c in _bb)))
        _p1 = _ob.matrix_world @ Vector((0, 0, max(c.z for c in _bb)))
        _worst = max(_worst, ((_p0 + _p1) / 2 - _centre).length, abs((_p1 - _p0).length - _dlen))
        # U5-grid fix (Dec 24): measure direction from the rod's own Z axis column of matrix_world. Subtracting two
        # float32 endpoints 3.3 mm apart at |coord|~3.7 has rounding ~2.4e-7 -> up to ~0.03 deg error (seen: 0.0288 deg
        # on Landed axis 0 -10 although its rotation equals rotation_difference(Z, adir)). Same 0.01 deg limit.
        _zcol = _ob.matrix_world.to_3x3() @ Vector((0, 0, 1))
        assert _angle_deg64(_zcol, _adir) <= 0.01, ('landed rod direction', _j, _i, _angle_deg64(_zcol, _adir))
        _worst_dir = max(globals().get('_worst_dir', 0.), _angle_deg64(_zcol, _adir))
assert _worst <= 1e-6, ('landed rods off Unit 6 world rods', _worst)
log['landed_axes'] = dict(count=_nax, per_axis=NDAX, span_L=gf.AX_SPAN_L, duty=AX_DUTY, alpha=AX_ALPHA,
                          fade=(3075, 3136), radius_world=AX_RADIUS, radius_L=gf.AX_RADIUS_L,
                          worst_rod_err=_worst, worst_dir_deg=_worst_dir, mapping='Landed axis j i -> g.AX[j] = Unit 6 Axis j i',
                          colour_flag='U5 per-axis colours vs U6 single colour (not changed)',
                          templates={k: dict(alpha=v[0], frame=v[3]) for k, v in _tpl_state.items()})
print('LANDED AXES (G7a)', _nax, 'radius %.6f world' % AX_RADIUS, 'worst rod err %.2e' % _worst, flush=True)

if os.environ.get('G3_STOP_BEFORE_BAKE'):
    print('G3 STOP BEFORE BAKE (probe mode, nothing saved)'); sys.exit(0)
sc.frame_start, sc.frame_end = 1, 3236   # fast bake clamps declared events to the scene range (landed leave 3331 holds to end)
rep = []
og.bake_objects(sc, LOCAL, prefix='Origin grid', rects=rects, shaft_floor=floor_local, report=rep,
                fast=True, progress_every=50, rect_cache=True)  # K1p PASS 16:02: 3.23x, diff 0.0
og.bake_objects(sc, COMMON, prefix='Common grid', rects=rects, shaft_floor=floor, report=rep,
                fast=True, progress_every=50, rect_cache=True)  # K1p PASS 16:02: 3.23x, diff 0.0
log['bake_report'] = rep

# ---- straight shafts at bend 0 (captured at f1600, two-way side view)
sc.frame_set(1600)
shafts = sorted([o for o in sc.objects if o.name.startswith('Shaft |')], key=lambda o: o.name)
def ends(o):
    zs = [c[2] for c in o.bound_box]
    M = o.matrix_world
    return M @ Vector((0, 0, min(zs))), M @ Vector((0, 0, max(zs)))
info = []
for s in shafts:
    p0, p1 = ends(s)
    info.append(dict(o=s, p0=p0.copy(), p1=p1.copy(), col=tuple(s.color), rot=s.matrix_world.to_quaternion(),
                     sx=s.scale[0], sy=s.scale[1], zmin=min(c[2] for c in s.bound_box), zmax=max(c[2] for c in s.bound_box)))
for i in info:
    i['rev'] = (i['p1'] - FARw).length < (i['p0'] - FARw).length   # True if local zmin end is the tip
log['shaft_rev'] = [i['rev'] for i in info]
# J64: no fork() at all; event B sits on O (log['b_origin']).
m = shafts[0].active_material
log['shaft_material_nodes'] = [n.bl_idname + ':' + n.name for n in m.node_tree.nodes] if m and m.use_nodes else None
log['shaft_material_blend'] = getattr(m, 'surface_render_method', None)
log['shaft_len_world'] = [round((i['p1'] - i['p0']).length, 4) for i in info]
coll = bpy.data.collections.new('Grammar dashes'); sc.collection.children.link(coll)

def key_alpha(o, frames_vals):
    o.color = o.color  # ensure RNA
    for f, a in frames_vals:
        c = list(o.color); c[3] = a; o.color = c
        o.keyframe_insert('color', index=3, frame=f)
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'

def piece(i, name, t0_, t1_, rgb):
    """A piece of shaft i from fraction t0_ to t1_ along FAR->tip, same mesh/material as the shaft."""
    s = i['o']; ob = bpy.data.objects.new(name, s.data); coll.objects.link(ob)
    ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = i['rot']
    span = i['zmax'] - i['zmin']; frac = (t1_ - t0_)
    d = (i['p1'] - i['p0'])
    # mesh z runs zmin..zmax; scale z by frac and place so that local zmin lands at t0_
    ob.scale = (i['sx'] * 1.0, i['sy'] * 1.0, s.scale[2] * frac)
    ob.location = i['p0'] + d * t0_ - (ob.rotation_quaternion @ Vector((0, 0, i['zmin'] * ob.scale[2])))
    ob.color = (*rgb, 0.)
    return ob

# dashes: 14 dashes per line, 55% duty, from FAR to tip
ND, DUTY = 14, .55
DASH_IN = tuple(WIN['DASH_IN']); DASH_OUT = tuple(WIN['DASH_OUT'])   # A00r: content-equivalent on the fixed map (was 1640-1700 / 1819-1869)
assert WIN['C1']['leave'] < DASH_OUT[0], ('C1 must be gone before the dash fade', WIN['C1'], DASH_OUT)  # J50: ab proof timing, post-slot -2   # arrows bunch -> dashed; landing -> vanish behind curves
ndash = 0
for i in info:
    rgb = i['col'][:3]
    for j in range(ND):
        a_ = j / ND; b_ = a_ + DUTY / ND
        ob = piece(i, 'Dash | %s | %02d' % (i['o'].name.split('| ')[-1], j), a_, b_, rgb)
        # the dashes nearest the tip vanish last (they disappear "behind" the curves from the hub view inward)
        tipdist = (1 - a_) if not i['rev'] else a_
        lag = int(round(tipdist * 10))
        key_alpha(ob, [(DASH_IN[0], 0.), (DASH_IN[1], 1.), (DASH_OUT[0] - lag, 1.), (DASH_OUT[1] - lag, 0.)])
        ndash += 1
log['dashes'] = dict(count=ndash, per_line=ND, duty=DUTY, fade_in=DASH_IN, fade_out=DASH_OUT)

# glow run: a short bright piece runs FAR -> tip along every straight shaft on "straight lines from the distant origin"
w_str = word_at('straight', 1541); w_ori = word_at('origin', 1585)
G0, G1 = w_str['f0'], w_ori['f1']
nglow = 0
for i in info:
    rgb = tuple(min(1., .45 * c + .55) for c in i['col'][:3])
    ob = piece(i, 'Glow run | %s' % i['o'].name.split('| ')[-1], 0., .07, rgb)
    span = G1 - G0
    for k_, f in enumerate(range(G0, G1 + 1)):
        t = (f - G0) / span; e = t * t * (3 - 2 * t)
        tt = e * .93
        if i['rev']: tt = .93 - tt
        d = (i['p1'] - i['p0'])
        ob.location = i['p0'] + d * tt - (ob.rotation_quaternion @ Vector((0, 0, i['zmin'] * ob.scale[2])))
        ob.keyframe_insert('location', frame=f)
        a = min(1., t / .15, (1 - t) / .2)
        c = list(ob.color); c[3] = max(0., a) * .9; ob.color = c; ob.keyframe_insert('color', index=3, frame=f)
    c = list(ob.color); c[3] = 0.; ob.color = c
    ob.keyframe_insert('color', index=3, frame=G0 - 1); ob.keyframe_insert('color', index=3, frame=G1 + 1)
    nglow += 1
log['glow'] = dict(count=nglow, frames=[G0, G1], words=[w_str, w_ori])

sc.frame_start, sc.frame_end = 1, 3236
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=False)
log['secs'] = round(time.time() - t0, 1); log['saved'] = str(OUT)
LOG.write_text(json.dumps(log, indent=1, default=str))
print('G3 BUILD OK', json.dumps({k: log[k] for k in ('L', 'dashes', 'glow', 'secs')}, default=str))
for r in rep: print('REPORT', r)
