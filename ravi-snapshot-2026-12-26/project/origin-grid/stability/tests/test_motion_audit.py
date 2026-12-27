"""Stub test for motion_audit.py (J60): real Unit 5 camera matrices, synthetic grids/objects. Pure Python."""
import json, sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import motion_audit as ma, camera_lookback as cl

ex = {int(k): np.array(v) for k, v in json.load(open(os.path.join(os.path.dirname(HERE), 'u5-camera-existing.json')))['frames'].items()}
new = cl.build_path()
O, FAR, AX = cl.O, cl.FAR, [np.asarray(a) for a in cl.AX]
# FA-J33: the camera dumps are pre-FA-J2 (tilted frame); the grids below are
# FILM_FRAME identity. Apply the same rigid re-frame stage1.py applied to the
# scene (TURN^-1 about O, audit axes) to every camera matrix, as in v8.
_ax = [np.array(v, float) / np.linalg.norm(v) for v in ((.978, -.208, 0), (.117, .550, .827), (-.172, -.809, .562))]
_az = _ax[2]; _axx = (_ax[0] - _az * (_ax[0] @ _az)); _axx /= np.linalg.norm(_axx)
_R = np.column_stack([_axx, np.cross(_az, _axx), _az])
_Minv = np.eye(4); _Minv[:3, :3] = _R.T; _Minv[:3, 3] = O - _R.T @ O
ex = {f: _Minv @ M for f, M in ex.items()}
new = {f: _Minv @ M for f, M in new.items()}
# Fixture geometry stays the look-back design geometry (old FAR, re-framed):
# with the FA-J3 equal-angle hub + this old camera path, G4 visible-span is
# 16.7 deg (limit 10) — that pairing is FA-J5's re-aimed camera to prove on
# the scene, not this stub's subject.
FAR = (_Minv @ np.array([3.9355, 2.8962, 1.785, 1.0]))[:3]
def rec(o, axes=AX, L=0.04):
    return dict(origin=list(map(float, o)), ax=list(axes[0]), ay=list(axes[1]), az=list(axes[2]), L=L)
def dump(cams, grids, objects=None):
    # GATE-EVAL-HOLES: a genuine world dump carries evaluated provenance
    return dict(res=[1280, 720], lens=35.0, sensor=36.0, camera={f: M.tolist() for f, M in cams.items()},
                grids=grids, objects=objects or {}, static_flags=[],
                eval_mode='depsgraph', not_evaluated=[], source='test.blend')
F = range(2972, 3237)
results = {}
def run(tag, d, expect, **kw):
    print('\n=====', tag)
    out = ma.analyse(json.loads(json.dumps(d)), (2972, 3236), refs={'O': O.tolist()}, **kw)
    results[tag] = (out['result'], expect, out['failed'])
    assert out['result'] == expect, (tag, out['result'], out['failed'])
    return out

C3 = {f: (rec(FAR, L=0.307) if f <= 3123 else None) for f in F}
LM = {f: (rec(O) if f >= 3075 else None) for f in F}
cams_new = {f: new[f] for f in F}; cams_old = {f: ex[f] for f in F}

# 1 new camera path, world-fixed grids -> PASS; numbers must match check_camera.py (C3 AX0 5.73/0.33, AX1 4.57/0.24, edge 17.8)
o = run('new path, world grids', dump(cams_new, {'Common grid': C3, 'Origin grid': LM}), 'PASS')
c3 = [e for e in o['events'] if e['prefix'] == 'Common grid'][0]
assert abs(c3['AX0']['total'] - 5.73) < 0.02 and abs(c3['AX1']['total'] - 4.57) < 0.02, c3
assert abs(c3['edge_on_min'] - 17.8) < 0.1, c3
# 2 old (existing) camera, same world grids -> FAIL G4 (J56: ~90 deg turn, edge-on 0.3)
run('existing camera', dump(cams_old, {'Common grid': C3, 'Origin grid': LM}), 'FAIL')
# 3 local grid 0.156 u off O (old LM) -> FAIL G3
off = {f: (rec(O + np.array([0.156, 0, 0])) if f >= 3075 else None) for f in F}
run('local off origin', dump(cams_new, {'Common grid': C3, 'Origin grid': off}), 'FAIL')
# 4 tilted distant grid (35 deg about AX0, old common_axes) -> FAIL G5 alignment
c, s = math.cos(math.radians(35)), math.sin(math.radians(35))
tilt = [AX[0], c * AX[1] + s * AX[2], -s * AX[1] + c * AX[2]]
run('tilted distant', dump(cams_new, {'Common grid': {f: (rec(FAR, tilt, 0.307) if f <= 3123 else None) for f in F}, 'Origin grid': LM}), 'FAIL')
# 5 skewed axes 41 deg -> FAIL G2
sk = [AX[0], (math.cos(math.radians(49)) * AX[0] + math.sin(math.radians(49)) * AX[1]), AX[2]]
run('skewed', dump(cams_new, {'Origin grid': {f: (rec(O, sk) if f >= 3075 else None) for f in F}}), 'FAIL')
# 6 grid pinned to the camera (origin = cam + fixed offset) -> FAIL G1 and G6
pinned = {f: (rec(new[f][:3, :3] @ np.array([0, 0, -0.2]) + new[f][:3, 3]) if f >= 3075 else None) for f in F}
run('grid pinned', dump(cams_new, {'Origin grid': pinned}), 'FAIL', free=[(3075, 3236)])
# 7 replacement grid with no gap (origin changes 3150) -> FAIL G6
rep = {f: (rec(O if f < 3150 else O + 0.01) if f >= 3075 else None) for f in F}
run('replacement jump', dump(cams_new, {'Origin grid': rep}), 'FAIL', free=[(3075, 3236)])
# 8 world rule: arrow pinned before the lens (FAIL W1), text card billboard at a fixed spot (OK-text),
#   screen-sized dot (FLAG W3), static world object (nothing)
def M(R, t, s=1.0):
    m = np.eye(4); m[:3, :3] = R * s; m[:3, 3] = t; return m
objs = {'Arrow pinned': dict(text=False, m={}), 'Tag | card': dict(text=True, m={}),
        'Dot screen': dict(text=False, m={}), 'Boat static': dict(text=False, m={}), 'Arrow billboard': dict(text=False, m={})}
for f in list(F)[::3]:
    C = new[f]
    objs['Arrow pinned']['m'][f] = M(C[:3, :3], C[:3, :3] @ [0.01, 0, -0.3] + C[:3, 3]).tolist()
    objs['Tag | card']['m'][f] = M(C[:3, :3], O + [0, 0, 0.05]).tolist()
    objs['Arrow billboard']['m'][f] = M(C[:3, :3], O + [0.02, 0, 0]).tolist()
    objs['Dot screen']['m'][f] = M(np.eye(3), O, 0.01 * np.linalg.norm(O - C[:3, 3])).tolist()
    objs['Boat static']['m'][f] = M(np.eye(3), O).tolist()
o = run('world rule', dump(cams_new, {}, objs), 'FAIL')
v = {w['name']: w for w in o['world']}
assert v['Arrow pinned']['verdict'].startswith('VIOLATION pinned')
assert v['Arrow billboard']['verdict'] == 'VIOLATION billboard'
assert v['Tag | card']['verdict'].startswith('OK-text')
assert v['Dot screen'].get('flag') and 'verdict' not in v['Dot screen']
assert 'Boat static' not in v
# 9 named U3/U4 grid (sampled object, scale 1 on / 1e-5 off) + text-card stack billboard with text=False
#   in the dump (old dump) -> grid event found, G1/G2/G6 run, stack = OK-text, overall PASS
objs9 = {'Grid \u2022 divisions': dict(text=False, type='EMPTY', m={}),
         'Word | speedboat': dict(text=False, m={}), 'Rim | speedboat': dict(text=False, m={})}
Rax = np.column_stack(AX)
for f in list(F)[::3]:
    C = new[f]
    objs9['Grid \u2022 divisions']['m'][f] = M(Rax, O, (0.5 if f == 3236 else 1.0) if f >= 3075 else 1e-5).tolist()  # exit shrink
    objs9['Word | speedboat']['m'][f] = M(C[:3, :3], O + [0, 0, 0.05]).tolist()
    objs9['Rim | speedboat']['m'][f] = M(C[:3, :3], O + [0, 0, 0.05]).tolist()
o = run('named grid + text stack', dump(cams_new, {}, objs9), 'PASS')
assert [e['prefix'] for e in o['events']] == ['Grid \u2022 divisions'], o['events']
v = {w['name']: w for w in o['world']}
assert v['Word | speedboat']['verdict'].startswith('OK-text'), v
assert v['Rim | speedboat']['verdict'].startswith('OK-text'), v

# ---- G0+G8-G11 frame rules (J1-checks, hardened as the render gate by GATE-harden): real camera path, synthetic dumps
WX = [np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])]
FF = list(F)                       # the gate needs every frame
def fd(grid_axes=WX, tail=O, alpha=lambda f: 1.0, covers=None, points=None, windows=((2980, 3236),), frames=None,
       axes_at=None, arrows=True, spec_grids=('Origin grid',), extra=None):
    fs = frames or FF
    ga = lambda f: (axes_at(f) if axes_at else grid_axes)
    d = dict(res=[1280, 720], lens=35.0, sensor=36.0, camera={f: new[f].tolist() for f in fs},
             grids={'Origin grid': {f: dict(rec(O, ga(f)), alpha=alpha(f), scale=1.0) for f in fs}},
             arrows={'canoe': {f: dict(tail=list(map(float, tail)), tip=list(map(float, O + [0.02, 0, 0])), ok=True) for f in fs}} if arrows else {},
             covers=covers if covers is not None else {'Rim | canoe': dict(owner='canoe', r=R(100, 100, 200, 140))},
             points=points if points is not None else {'Pin | kayak': dict(owner='kayak', kind='pin', r=R(240, 110, 250, 120))},
             spec=dict(windows=[dict(a=a, b=b, grids=['Origin grid'], alpha_min=0.2, scale_min=0.9) for a, b in windows],
                       grids=[dict(name=n, arrows='*') for n in spec_grids]), source='test.blend',
             missing=[], dup_arrows=[], frames_range=[FF[0], FF[-1]],
             eval_mode='depsgraph', not_evaluated=[])   # GATE-EVAL-HOLES: genuine evaluated provenance
    d.update(extra or {})
    return d
def frun(tag, d, expect, failed=(), gate=True):
    print('\n=====', tag)
    out = ma.frame_rules(json.loads(json.dumps(d)), gate=gate)
    results[tag] = (out['result'], expect, out['failed'])
    assert out['result'] == expect, (tag, out['result'], out['failed'])
    assert set(failed) <= set(out['failed']), (tag, out['failed'])
    return out
R = lambda x0, y0, x1, y1: {f: [x0, y0, x1, y1] for f in FF}
# 10 world-aligned grid at the hub, on all window, card 40 px clear of the pin, model on its OWN pin -> PASS
o = frun('G8-11 clean', fd(covers={'Rim | canoe': dict(owner='canoe', r=R(100, 100, 200, 140)),
                                 'Model | cutter': dict(owner='cutter', r=R(400, 400, 460, 460))},
                         points={'Pin | kayak': dict(owner='kayak', kind='pin', r=R(240, 110, 250, 120)),
                                 'Pin | cutter': dict(owner='cutter', kind='pin', r=R(420, 420, 430, 430))}), 'PASS')
# 11 grid in the camera-derived U5 frame (Z 55.8 deg off world Z, case #18) -> FAIL G8
# (FA-J33: cl.AX is identity now; the old tilted axes are _R's columns)
TILT = [_R[:, i] for i in range(3)]
o = frun('G8 tilted (U5 #18)', fd(grid_axes=TILT), 'FAIL', ['G8'])
g8 = [c for c in o['checks'] if c['code'] == 'G8'][0]
assert g8['worst_deg'] >= 55.8 - 0.2, g8          # signed: worst axis may be X/Y (larger), Z alone is 55.8
assert abs(ma.ang(TILT[2], ma.WORLD_Z) - 55.8) < 0.2
# 12 tails at FAR while the landed grid sits at O (case #24, 1.023 u) -> FAIL G9
o = frun('G9 hub off (U5 #24)', fd(tail=FAR), 'FAIL', ['G9'])
g9 = [c for c in o['checks'] if c['code'] == 'G9'][0]
assert abs(g9['worst_u'] - 1.023) < 0.01 and g9['worst_px'] > 1, g9
# 13 grid alpha 0 from f3100 inside the subject window (case #9 shape) -> FAIL G10; dimming -> FAIL in the gate, FLAG in scout
frun('G10 grid gone (U4 #9)', fd(alpha=lambda f: 0.0 if f >= 3100 else 1.0), 'FAIL', ['G10'])
frun('G10 dim = FAIL (gate)', fd(alpha=lambda f: 0.3 if f >= 3100 else 1.0), 'FAIL', ['G10'])
o = frun('G10 dim = FLAG (scout)', fd(alpha=lambda f: 0.3 if f >= 3100 else 1.0), 'PASS', gate=False)
assert any(m.startswith('FLAG G10') for m in o['flags']), o['flags']
# 14 model over ANOTHER boat's pin (case #10 shape) and a card 5 px from a ball -> FAIL G11 with both pairs
o = frun('G11 overlap (U4 #10)', fd(covers={'Model | cutter': dict(owner='cutter', r=R(400, 400, 460, 460)),
                                          'Drum 2 rim': dict(owner=None, r=R(100, 100, 200, 140))},
                                  points={'Pin | houseboat': dict(owner='houseboat', kind='pin', r=R(430, 440, 440, 450)),
                                          'Pin | speedboat': dict(owner='speedboat', kind='pin', r=R(205, 120, 215, 130))}), 'FAIL', ['G11'])
assert {(r['cover'], r['point']) for r in o['rows']} == {('Model | cutter', 'Pin | houseboat'), ('Drum 2 rim', 'Pin | speedboat')}, o['rows']
assert ma.rect_gap([0, 0, 10, 10], [15, 0, 20, 10]) == 5 and ma.rect_gap([0, 0, 10, 10], [5, 5, 20, 20]) == -5

# ---- REV-checks synthetic bad scenes: each must now FAIL the gate (GATE-harden)
# R1 sampling: a step-4 dump is not a gate (G0), and a 2-frame tilt between step-4 samples is caught at step 1
frun('R1a step-4 dump -> G0', fd(frames=FF[::4]), 'FAIL', ['G0'])
blip = lambda f: TILT if f in (3001, 3002) else WX
frun('R1b 2-frame tilt, step 1', fd(axes_at=blip), 'FAIL', ['G8'])
o = frun('R1c same tilt missed at scout step 4', fd(axes_at=blip, frames=FF[::4]), 'PASS', gate=False)
# R2 G8 sign/identity: Z down + X/Y swapped (passed at 0.00 deg before) ; X/Y swapped with Z up (left-handed) ; yaw 90
frun('R2a Z down, X/Y swapped', fd(grid_axes=[WX[1], WX[0], -WX[2]]), 'FAIL', ['G8'])
frun('R2b X/Y swapped, left-handed', fd(grid_axes=[WX[1], WX[0], WX[2]]), 'FAIL', ['G8'])
frun('R2c yaw 90 (SIZE/HISTORY rotated)', fd(grid_axes=[WX[1], -WX[0], WX[2]]), 'FAIL', ['G8'])
# R3 missing spec objects: spec lists Common grid, dump has only Origin grid (live U6 case) ; reader-side missing ; dup arrows
frun('R3a spec grid absent (U6 Common grid)', fd(spec_grids=('Origin grid', 'Common grid')), 'FAIL', ['G0'])
frun('R3b reader missing list', fd(extra=dict(missing=['objects matching ^Drum \\d+ rim$'])), 'FAIL', ['G0'])
frun('R3c duplicate shaft key', fd(extra=dict(dup_arrows=['canoe'])), 'FAIL', ['G0'])
d = fd(spec_grids=('Origin grid', 'Common grid')); d['spec']['waivers'] = {'missing:Common grid': 'U6 has no common grid by design (test)'}
o = frun('R3d written waiver accepted', d, 'PASS')
assert any(m.startswith('WAIVED') for m in o['flags'])
# R4 no arrows: grid 10 u from the hub, arrows absent -> FAIL (was INFO/PASS) ; empty covers/points -> FAIL
frun('R4a no arrows', fd(arrows=False, tail=O + [10, 0, 0]), 'FAIL', ['G9'])
frun('R4b G11 empty', fd(covers={}, points={}), 'FAIL', ['G11'])
# R5 no windows: arrows on with no grid -> FAIL (was FLAG/PASS)
frun('R5 no window', fd(windows=(), alpha=lambda f: 0.0), 'FAIL', ['G10'])
# R6 near-invisible grid inside the window: alpha 0.051 (passed before) -> FAIL floor
frun('R6 alpha 0.051 in window', fd(alpha=lambda f: 0.051), 'FAIL', ['G10'])
# R7 own-head exemption: model exactly over its OWN head -> FAIL (pin exemption only)
frun('R7 model over own head', fd(covers={'Model | cutter': dict(owner='cutter', r=R(400, 400, 460, 460))},
                                  points={'Head | cutter': dict(owner='cutter', kind='head', r=R(420, 420, 430, 430))}), 'FAIL', ['G11'])
# R8 faint tilted grid: 90 deg tilt at alpha 0.049 (hidden from G8 before) -> FAIL G8 (window off so only G8 speaks)
frun('R8 faint 90-deg grid', fd(grid_axes=[WX[0], WX[2], -WX[1]], alpha=lambda f: 0.049, windows=((2972, 2972),)), 'FAIL', ['G8'])
# R9 unresolved tail (no head / degenerate shaft) -> FAIL G9
d = fd(); [r.update(ok=False) for r in d['arrows']['canoe'].values()]
frun('R9 tail unresolvable', d, 'FAIL', ['G9'])

# ---- G11 refinements (G11-FRAME-CHECK.md)
# cone bbox corner overlaps the card but the cone silhouette is 10 px clear -> PASS
cone = {f: [[300, 300], [340, 300], [320, 260]] for f in FF}          # triangle; bbox 300-340 x 260-300
o = frun('G11 cone shape clear of card corner', fd(covers={'Rim | canoe': dict(owner='canoe', r=R(336, 200, 400, 270))},
                                                 points={'Head | kayak': dict(owner='kayak', kind='head', r=R(300, 260, 340, 300), poly=cone)}), 'PASS')
assert ma.rect_gap([336, 200, 400, 270], [300, 260, 340, 300]) < 0           # the box alone reads an overlap (old false hit)
assert abs(ma.poly_rect_gap(cone[FF[0]], [336, 200, 400, 270]) - 9.84) < 0.05  # the cone is 9.8 px clear
# card corner 4.9 px from the slanted cone edge: real clearance FAIL, measured on the cone, not the box
o = frun('G11 cone shape too close', fd(covers={'Rim | canoe': dict(owner='canoe', r=R(333, 200, 400, 275))},
                                      points={'Head | kayak': dict(owner='kayak', kind='head', r=R(300, 260, 340, 300), poly=cone)}), 'FAIL', ['G11'])
row = o['rows'][0]; assert 4 < row['worst_px'] < 6, row
# off-screen overlap: both rects overlap only outside the frame -> clipped -> PASS
frun('G11 off-screen overlap clipped', fd(covers={'Rim | canoe': dict(owner='canoe', r=R(1300, 100, 1400, 140))},
                                        points={'Pin | kayak': dict(owner='kayak', kind='pin', r=R(1290, 110, 1350, 120))}), 'PASS')
# moving cover: clearance-only while flying in -> FLAG/PASS ; overlap while flying in -> FAIL tagged moving ; settled overlap tagged settled
fly = {f: [100 + 5 * (f - FF[0]), 100, 200 + 5 * (f - FF[0]), 140] for f in FF}
o = frun('G11 moving clearance only', fd(covers={'Rim | canoe': dict(owner='canoe', r=fly)},
                                       points={'Pin | kayak': dict(owner='kayak', kind='pin', r={f: [fly[f][2] + 4, 110, fly[f][2] + 14, 120] for f in FF})}), 'PASS')
assert any(m.startswith('FLAG G11') for m in o['flags'])
o = frun('G11 moving overlap', fd(covers={'Rim | canoe': dict(owner='canoe', r=fly)},
                                points={'Pin | kayak': dict(owner='kayak', kind='pin', r={f: [fly[f][2] - 4, 110, fly[f][2] + 6, 120] for f in FF})}), 'FAIL', ['G11'])
assert o['rows'][0]['overlap_moving'] and not o['rows'][0]['overlap_settled'], o['rows'][0]
o = frun('G11 settled overlap', fd(covers={'Rim | canoe': dict(owner='canoe', r=R(100, 100, 200, 140))},
                                 points={'Pin | kayak': dict(owner='kayak', kind='pin', r=R(195, 110, 205, 120))}), 'FAIL', ['G11'])
assert o['rows'][0]['overlap_settled'] and not o['rows'][0]['overlap_moving'], o['rows'][0]
assert ma.poly_rect_gap([[0, 0], [10, 0], [5, 10]], [20, 0, 30, 10]) == 10
assert ma.poly_rect_gap([[0, 0], [10, 0], [5, 10]], [4, 1, 6, 3]) < 0
assert ma.clip_rect([-10, -10, 5, 5], [1280, 720]) == [0, 0, 5, 5] and ma.clip_rect([1300, 0, 1400, 10], [1280, 720]) is None

# ---- REV-GATE probes (GATE-fix2): multi-origin assignment, per-grid G10, sampled range, dump match,
#      no-rect/partial, faint arrow, spec-redefined world. Bad scenes FAIL; correct multi-origin PASSes.
def multi(common_origin=None, common_alpha=1.0):
    co = FAR if common_origin is None else common_origin
    return dict(res=[1280, 720], lens=35.0, sensor=36.0, camera={f: new[f].tolist() for f in FF},
        grids={'Origin grid': {f: dict(rec(O, WX), alpha=1.0, scale=1.0) for f in FF},
               'Common grid': {f: dict(rec(co, WX), alpha=common_alpha, scale=1.0) for f in FF}},
        arrows={'canoe': {f: dict(tail=list(map(float, O)), tip=list(map(float, O + [0.02, 0, 0])), ok=True) for f in FF},
                'kayak': {f: dict(tail=list(map(float, FAR)), tip=list(map(float, FAR + [0.02, 0, 0])), ok=True) for f in FF}},
        covers={'Rim | canoe': dict(owner='canoe', r=R(100, 100, 200, 140))},
        points={'Pin | kayak': dict(owner='kayak', kind='pin', r=R(240, 110, 250, 120))},
        spec=dict(windows=[dict(a=FF[0], b=FF[-1], grids=['Origin grid', 'Common grid'], alpha_min=0.2, scale_min=0.9)],
                   grids=[dict(name='Origin grid', arrows=['canoe']), dict(name='Common grid', arrows=['kayak'])]),
        missing=[], dup_arrows=[], frames_range=[FF[0], FF[-1]], source='test.blend',
        eval_mode='depsgraph', not_evaluated=[])
frun('P1 multi-origin correct (grids at O and FAR)', multi(), 'PASS')
frun('P1b common grid off its hub', multi(common_origin=FAR + np.array([0.1, 0, 0])), 'FAIL', ['G9'])
frun('P2c G10 max-masking (Common gone, Origin bright)', multi(common_alpha=0.0), 'FAIL', ['G10'])
d = fd(alpha=lambda f: 0.21); d['spec']['windows'][0]['alpha_min'] = 0.9
frun('P3 alpha 0.21 vs intended 0.9', d, 'FAIL', ['G10'])
d = fd(); del d['spec']['windows'][0]['alpha_min']
frun('P3b window without alpha_min', d, 'FAIL', ['G10'])
frun('P4 window beyond sampled frames', fd(frames=FF[:10], extra=dict(frames_range=[FF[0], FF[0] + 9])), 'FAIL', ['G10'])
yaw = [np.array([math.cos(math.radians(30)), math.sin(math.radians(30)), 0]),
       np.array([-math.sin(math.radians(30)), math.cos(math.radians(30)), 0]), WX[2]]
d = fd(grid_axes=yaw); d['spec']['x_dir'] = list(yaw[0]); d['spec']['y_dir'] = list(yaw[1])
frun('P5 spec x_dir/y_dir cannot redefine world', d, 'FAIL', ['G8'])
d = fd(); [r.update(scale=0.001) for r in d['grids']['Origin grid'].values()]
frun('P6 grid shrunk to a dot in window', d, 'FAIL', ['G10'])
d = fd(); del d['spec']['windows'][0]['scale_min']
frun('P6b window without scale_min', d, 'FAIL', ['G10'])
frun('P12 cover rect None on every frame', fd(covers={'Rim | canoe': dict(owner='canoe', r={f: None for f in FF})}), 'FAIL', ['G11'])
d = fd(); d['covers']['Rim | canoe']['partial'] = [FF[0], FF[1]]
frun('P19 partial (truncated) rect', d, 'FAIL', ['G11'])
d = fd(); d['covers']['Rim | canoe']['partial'] = [FF[0]]
d['spec']['waivers'] = {'partial:Rim | canoe': 'card enters from behind camera by design (test)'}
frun('P19b partial with written waiver', d, 'PASS')
d = fd(); d['arrows']['kayak'] = {f: None for f in FF}
frun('P22 assigned arrow never present (faint/hidden)', d, 'FAIL', ['G9'])
d = fd(); d['spec']['grids'] = ['Origin grid']
frun('P1c grid without assignment', d, 'FAIL', ['G9'])
# P17: empty analyse FAILs; mismatched dumps FAIL the CLI gate; matching dumps PASS it
o = ma.analyse(json.loads(json.dumps(dump(cams_new, {}, {}))), (2972, 3236), refs={'O': O.tolist()})
assert o['result'] == 'FAIL' and 'G0' in o['failed'], o
results['P17a empty analyse'] = ('FAIL', 'FAIL', o['failed'])
wd2 = dump(cams_new, {'Origin grid': LM}); wd2['static_flags'] = ['Flash is parented to the camera']
o = ma.analyse(json.loads(json.dumps(wd2)), (2972, 3236), refs={'O': O.tolist()})
assert o['result'] == 'FAIL' and 'W4' in o['failed'], o
o = ma.analyse(json.loads(json.dumps(wd2)), (2972, 3236), refs={'O': O.tolist()},
               waivers={'w4:Flash': 'camera flash device (test)'})
assert o['result'] == 'PASS', o
results['W4 waiver honoured'] = ('PASS', 'PASS', [])

# ---- CLI: a gate run from a frame dump without the G1-G7/W world dump FAILs ("G1-7 not run"), never a G8-G11-only PASS
import tempfile
tmp = tempfile.mkdtemp(); fp = os.path.join(tmp, 'fd.json'); op = os.path.join(tmp, 'out.json')
json.dump(json.loads(json.dumps(fd())), open(fp, 'w'))
rc = ma.main(['--from-frame-dump', fp, '--out', op]); o = json.load(open(op))
assert rc == 1 and 'G1-7 not run' in o['failed'], (rc, o['failed'])
wp = os.path.join(tmp, 'wd.json')
wd = dump(cams_new, {'Origin grid': LM}); wd['source'] = 'other-scene.blend'
json.dump(json.loads(json.dumps(wd)), open(wp, 'w'))
rc = ma.main(['--from-frame-dump', fp, '--from-dump', wp, '--out', op]); o = json.load(open(op))
assert rc == 1 and 'G0 dump mismatch' in o['failed'], (rc, o['failed'])     # P17 mismatched scene
wd['source'] = 'test.blend'; json.dump(json.loads(json.dumps(wd)), open(wp, 'w'))
rc = ma.main(['--from-frame-dump', fp, '--from-dump', wp, '--out', op]); o = json.load(open(op))
assert rc == 0 and o['result'] == 'PASS', (rc, o['failed'])                  # matching dumps: full gate PASS
results['P17b dump cross-check'] = ('PASS', 'PASS', [])
rc = ma.main(['--from-frame-dump', fp, '--scout', '--out', op]); o = json.load(open(op))
assert rc == 0 and o['options']['gate'] is False
results['CLI gate needs G1-G7'] = ('FAIL', 'FAIL', ['G1-7 not run'])

# ---- GATE-EVAL-HOLES (REV-GATE-EVAL probe): stored-key / partially unevaluated dumps never pass a gate
# frame dump: the exact REV probe (eval_mode='fcurve', not_evaluated non-empty) was PASS, now FAIL G0
frun('EH1 frame fcurve + not_evaluated (REV probe)',
     fd(extra=dict(eval_mode='fcurve', not_evaluated=['Origin grid', 'Shaft | canoe'])), 'FAIL', ['G0'])
d = fd(); del d['eval_mode']
frun('EH2 frame dump, eval_mode missing (old dump)', d, 'FAIL', ['G0'])
d = fd(); del d['not_evaluated']
frun('EH3 frame dump, not_evaluated list missing', d, 'FAIL', ['G0'])
frun('EH4 frame not_evaluated, no waiver',
     fd(extra=dict(not_evaluated=['Origin grid'])), 'FAIL', ['G0'])
d = fd(extra=dict(not_evaluated=['Origin grid']))
d['spec']['waivers'] = {'not_evaluated:Origin grid': 'grid empty disabled in viewport by design (test)'}
o = frun('EH5 frame not_evaluated, per-name waiver', d, 'PASS')
assert any(m.startswith('WAIVED G0') for m in o['flags']), o['flags']
d = fd(extra=dict(not_evaluated=['Origin grid', 'Shaft | canoe']))
d['spec']['waivers'] = {'not_evaluated:Origin grid': 'explained (test)'}   # canoe not waived
frun('EH6 waiver covers one name only', d, 'FAIL', ['G0'])
# no waiver can rescue a stored-key dump
d = fd(extra=dict(eval_mode='fcurve'))
d['spec']['waivers'] = {'eval_mode': 'trust me (test)'}
frun('EH7 eval_mode is unwaivable', d, 'FAIL', ['G0'])
# scout is a look, not a gate: same bad provenance reports but does not fail
o = frun('EH8 scout fcurve + not_evaluated', fd(extra=dict(eval_mode='fcurve', not_evaluated=['Origin grid'])),
         'PASS', gate=False)
assert any(m.startswith('FLAG G0') for m in o['flags']), o['flags']
# world dump / analyse path: same holes, same G0
def arun(tag, d, expect, **kw):
    print('\n=====', tag)
    out = ma.analyse(json.loads(json.dumps(d)), (2972, 3236), refs={'O': O.tolist()}, **kw)
    results[tag] = (out['result'], expect, out['failed'])
    assert out['result'] == expect, (tag, out['result'], out['failed'])
    return out
wdg = dump(cams_new, {'Origin grid': LM})
arun('EH9 world genuine depsgraph', wdg, 'PASS')
arun('EH10 world fcurve', dict(wdg, eval_mode='fcurve'), 'FAIL')
d = dict(wdg); del d['eval_mode']
arun('EH11 world eval_mode missing', d, 'FAIL')
arun('EH12 world not_evaluated, no waiver', dict(wdg, not_evaluated=['Shaft | canoe']), 'FAIL')
arun('EH13 world not_evaluated, per-name waiver', dict(wdg, not_evaluated=['Shaft | canoe']), 'PASS',
     waivers={'not_evaluated:Shaft | canoe': 'disabled in viewport by design (test)'})
arun('EH14 world scout fcurve', dict(wdg, eval_mode='fcurve', not_evaluated=['Shaft | canoe']), 'PASS',
     gate=False)
# CLI: dump-fed gate paths (frame bad / world bad / waived / standalone)
json.dump(json.loads(json.dumps(fd(extra=dict(eval_mode='fcurve')))), open(fp, 'w'))
wd['source'] = 'test.blend'; json.dump(json.loads(json.dumps(wd)), open(wp, 'w'))
rc = ma.main(['--from-frame-dump', fp, '--from-dump', wp, '--out', op]); o = json.load(open(op))
assert rc == 1 and 'G0' in o['failed'], (rc, o['failed'])                    # stored-key frame dump
json.dump(json.loads(json.dumps(fd())), open(fp, 'w'))
json.dump(json.loads(json.dumps(dict(wd, eval_mode='fcurve'))), open(wp, 'w'))
rc = ma.main(['--from-frame-dump', fp, '--from-dump', wp, '--out', op]); o = json.load(open(op))
assert rc == 1 and 'G0' in o['old']['failed'], (rc, o['old'])                # stored-key world dump
d = fd(extra=dict(not_evaluated=['Origin grid']))
d['spec']['waivers'] = {'not_evaluated:Origin grid': 'explained (test)'}
json.dump(json.loads(json.dumps(d)), open(fp, 'w'))
json.dump(json.loads(json.dumps(dict(wd, not_evaluated=['Origin grid']))), open(wp, 'w'))
rc = ma.main(['--from-frame-dump', fp, '--from-dump', wp, '--out', op]); o = json.load(open(op))
assert rc == 0 and o['result'] == 'PASS', (rc, o['failed'])                  # spec waiver covers both dumps
json.dump(json.loads(json.dumps(dict(wd, eval_mode='fcurve'))), open(wp, 'w'))
rc = ma.main(['--from-dump', wp, '--frames', '2972-3236', '--out', op]); o = json.load(open(op))
assert rc == 1 and 'G0' in o['failed'], (rc, o['failed'])                    # standalone analyse gate
rc = ma.main(['--from-dump', wp, '--frames', '2972-3236', '--scout', '--out', op]); o = json.load(open(op))
assert rc == 0 and o['options']['gate'] is False, (rc, o['failed'])          # standalone scout look
json.dump(json.loads(json.dumps(dict(wd, not_evaluated=['Shaft | canoe']))), open(wp, 'w'))
rc = ma.main(['--from-dump', wp, '--frames', '2972-3236', '--out', op]); o = json.load(open(op))
assert rc == 1 and 'G0' in o['failed'], (rc, o['failed'])
rc = ma.main(['--from-dump', wp, '--frames', '2972-3236', '--out', op,
              '--waiver', 'not_evaluated:Shaft | canoe=disabled in viewport by design (test)'])
o = json.load(open(op))
assert rc == 0 and o['result'] == 'PASS', (rc, o['failed'])                  # standalone per-name waiver
results['EH15 CLI dump-fed provenance'] = ('PASS', 'PASS', [])

# ---- GATE-WAIVER-REASON: a waiver is a written reason; blank/whitespace/non-string reasons FAIL G0, never waive
for i, blank in enumerate(('', '   ', '\t\n', None)):
    d = fd(extra=dict(not_evaluated=['Origin grid']))
    d['spec']['waivers'] = {'not_evaluated:Origin grid': blank}
    o = frun('WR%d frame provenance waiver, blank reason %r' % (i + 1, blank), d, 'FAIL', ['G0'])
    assert any('no written reason' in c['msg'] for c in o['checks'] if not c['ok']), o['checks']
# must() path: missing spec object waived with a blank reason -> FAIL; with a reason -> PASS
d = fd(extra=dict(missing=['Shaft | ghost'])); d['spec']['waivers'] = {'missing:Shaft | ghost': ' '}
frun('WR5 must() missing-object waiver, blank reason', d, 'FAIL', ['G0'])
d = fd(extra=dict(missing=['Shaft | ghost'])); d['spec']['waivers'] = {'missing:Shaft | ghost': 'removed from the unit by design (test)'}
o = frun('WR6 must() missing-object waiver, written reason', d, 'PASS')
assert any(m.startswith('WAIVED G0') for m in o['flags']), o['flags']
# real reason still waives provenance (EH5 equivalent kept explicit)
d = fd(extra=dict(not_evaluated=['Origin grid']))
d['spec']['waivers'] = {'not_evaluated:Origin grid': 'grid empty disabled in viewport by design (test)'}
frun('WR7 frame provenance waiver, written reason', d, 'PASS')
# scout: blank waiver reported as FLAG, never fails
d = fd(); d['spec']['waivers'] = {'no_windows': ''}
o = frun('WR8 scout blank waiver is a FLAG', d, 'PASS', gate=False)
assert any('no written reason' in m for m in o['flags']), o['flags']
# analyse (world) path
arun('WR9 world waiver, blank reason', dict(wdg, not_evaluated=['Shaft | canoe']), 'FAIL',
     waivers={'not_evaluated:Shaft | canoe': '  '})
arun('WR10 world waiver, written reason', dict(wdg, not_evaluated=['Shaft | canoe']), 'PASS',
     waivers={'not_evaluated:Shaft | canoe': 'disabled in viewport by design (test)'})
arun('WR11 world w4 waiver, blank reason', dict(wdg, static_flags=['Flash pinned to camera (test)']), 'FAIL',
     waivers={'w4:Flash': ''})
# CLI --waiver name= (empty after '=') FAILs; name=reason PASSes
json.dump(json.loads(json.dumps(dict(wd, not_evaluated=['Shaft | canoe']))), open(wp, 'w'))
rc = ma.main(['--from-dump', wp, '--frames', '2972-3236', '--out', op, '--waiver', 'not_evaluated:Shaft | canoe=']); o = json.load(open(op))
assert rc == 1 and 'G0' in o['failed'], (rc, o['failed'])
rc = ma.main(['--from-dump', wp, '--frames', '2972-3236', '--out', op, '--waiver', 'not_evaluated:Shaft | canoe=   ']); o = json.load(open(op))
assert rc == 1 and 'G0' in o['failed'], (rc, o['failed'])
rc = ma.main(['--from-dump', wp, '--frames', '2972-3236', '--out', op, '--waiver', 'not_evaluated:Shaft | canoe=disabled by design (test)']); o = json.load(open(op))
assert rc == 0 and o['result'] == 'PASS', (rc, o['failed'])
results['WR12 CLI --waiver blank vs written'] = ('PASS', 'PASS', [])

# ---- GATE-READER-HIDE: keyed hide_render is evaluated per frame, never the saved static flag
class _FC:
    """Constant-interpolation boolean F-curve stub (Blender keys bools with CONSTANT; value held until next key)."""
    def __init__(self, keys): self.keys = sorted(keys)
    def evaluate(self, f):
        v = self.keys[0][1]
        for kf, kv in self.keys:
            if f >= kf: v = kv
        return float(v)
fc = {('hide_render', 0): _FC([(1, 1), (721, 0), (1296, 1)])}   # U2 card: hidden, shown f721-1295, hidden again
# saved static flag True (file saved at a hidden frame) must not hide it while keyed visible
assert ma.keyed_flag(fc, 'hide_render', True, 720) is True      # hidden at f
assert ma.keyed_flag(fc, 'hide_render', True, 721) is False     # visible at f+1
assert ma.keyed_flag(fc, 'hide_render', True, 1295) is False and ma.keyed_flag(fc, 'hide_render', False, 1296) is True
# saved static flag False must not show it while keyed hidden
assert ma.keyed_flag(fc, 'hide_render', False, 100) is True
# unkeyed property -> static flag; other paths do not leak (hide_viewport curve never decides hide_render)
assert ma.keyed_flag({}, 'hide_render', True, 5) is True and ma.keyed_flag(None, 'hide_render', False, 5) is False
fcv = {('hide_viewport', 0): _FC([(1, 1)])}
assert ma.keyed_flag(fcv, 'hide_render', False, 5) is False and ma.keyed_flag(fcv, 'hide_viewport', False, 5) is True
# animsys float->bool threshold (>= 0.5), for a non-constant (bezier) key between 0 and 1
class _Lin:
    def __init__(self, a, b): self.a, self.b = a, b
    def evaluate(self, f): return self.a + (self.b - self.a) * f / 10
assert ma.keyed_flag({('hide_render', 0): _Lin(0, 1)}, 'hide_render', False, 4) is False
assert ma.keyed_flag({('hide_render', 0): _Lin(0, 1)}, 'hide_render', False, 5) is True
# reader wiring: on() and the grid-segment alpha both use the per-frame hide, no static hide_render left in frame_dump
import inspect
src = inspect.getsource(ma.frame_dump)
assert 'not hidden(o, f)' in src and 'not hidden(c, f)' in src, 'frame_dump not wired to per-frame hide'
assert 'not o.hide_render' not in src and 'not c.hide_render' not in src, 'static hide_render still read in frame_dump'
results['GATE-READER-HIDE keyed hide per frame'] = ('PASS', 'PASS', [])

print('\nTEST SUMMARY'); [print(' ', k, r) for k, r in results.items()]
print('ALL STUB TESTS PASS')
