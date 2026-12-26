"""Shared world-space helpers for Unit 5 atomic edits A01-A03 (Hadi 15:18/15:21: objects live in
the world, only the camera moves). No camera input anywhere in the placement maths here.

World = g.W(local) exactly as stage.decompose (E0 + TURN @ (p*S)). Scene clock: v7 frame g ->
v6/base frame w(g) via u5-timemap-v7.json (Fritsch-Carlson, same make_w as u5_timemap.py) ->
base time t = (w-1)/30 (build.py moment()).
"""
import json, sys
from pathlib import Path
from mathutils import Vector as V
ROOT = Path('/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0, str(ROOT / 'origin-grid/prep'))
import u5geom as g                                     # noqa: E402

FARw = g.W(g.FAR)          # same FAR the grid specs use (g3_build_u5v7.py: FARw = g.W(g.FAR))
Ow = g.W(g.O)              # local origin O
S = g.S
F_PX = 1280 * 35 / 36      # stage.F: focal length in pixels (35 mm lens, 36 mm sensor, 1280 px)

PLAN = json.loads((ROOT / 'unit5-ravi-v2/project/motion-plan.json').read_text())['B053.1']
BEGIN, CLOSE, LOCAL = PLAN['in']          # 51.667, 54.46, 56.27 s
RETURN, WIDE = PLAN['out']                # 61.5, 65.9 s
MAP = json.loads((ROOT / 'origin-grid/grammar/u5-timemap-v7.json').read_text())


import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'grammar'))
from timewarp import make_w, build   # A00c: same curve as u5_timemap.py

W_DEFAULT, W_PREFIX = build(MAP)   # A00c
# The joint is ONE world point per frame on the BEND STORY clock = the default map (arcs, heads, pins),
# A00c: the map now has a prefix clock for the camera only; common run, hearth, arcs, heads and prints all
# share the default clock, so the joint is on the same clock as the voice it illustrates.
W_JOINT = W_DEFAULT

def t_of(gf, w=W_JOINT): return (w(gf) - 1) / 30.0

def ease(x): x = max(0., min(1., x)); return x*x*(3-2*x)

# U5-apply fix (Dec 24 16:25): in the v7 scene the bend (Common run + arcs) is only on screen from "Or"
# (f~1743) to f~2084, not from BEGIN 51.67 s: v7 shows straight lines during the dolly and the A/B line.
# With BEGIN the joint was already 79% of the way to O on the first visible bend frame (a one-frame pop
# from straight to bent) and 4% short of FAR on the last. calibrate(scene) reads the scene's own bend
# visibility ('Common run' alpha keys) and starts the in-travel / ends the out-travel there; arrival at O
# (LOCAL) and departure (RETURN) are unchanged. Call it before using u_joint/joint_world.
BEND_IN_T, BEND_OUT_T = BEGIN, WIDE
CAL = {}

def calibrate(scene):
    global BEND_IN_T, BEND_OUT_T
    import bpy
    o = bpy.data.objects['Common run']
    fc = o.animation_data.action.fcurves.find('color', index=3)
    vis = [f for f in range(scene.frame_start, scene.frame_end + 1) if fc.evaluate(f) > 1e-3]
    assert vis, 'Common run never visible'
    runs, start = [], vis[0]
    for a, b in zip(vis, vis[1:] + [None]):
        if b != a + 1: runs.append((start, a)); start = b
    lo = [r for r in runs if t_of(r[0]) < LOCAL <= t_of(r[1])]
    assert len(lo) == 1, ('bend visible runs', runs)
    f_in, f_out = lo[0]
    assert t_of(f_out) > RETURN, ('bend hides before RETURN', runs)
    BEND_IN_T, BEND_OUT_T = t_of(f_in - 1), min(WIDE, t_of(f_out + 1))
    CAL.update(bend_visible=[f_in, f_out], bend_in_t=BEND_IN_T, bend_out_t=BEND_OUT_T, runs=runs)
    return CAL

def u_joint(t):
    """World parameter along FAR->O: 0 = FAR, 1 = O. Leaves FAR when the bend appears (calibrate), reaches
    O at LOCAL, rests at O LOCAL..RETURN, back at FAR when the bend leaves the screen. Eased in time, no camera."""
    if t <= BEND_IN_T or t >= BEND_OUT_T: return 0.0
    if t < LOCAL: return ease((t - BEND_IN_T) / (LOCAL - BEND_IN_T))
    if t <= RETURN: return 1.0
    return 1.0 - ease((t - RETURN) / (BEND_OUT_T - RETURN))

def joint_world(t): return FARw.lerp(Ow, u_joint(t))
def joint_local(t): return g.FAR.lerp(g.O, u_joint(t))   # base/local coords (FAR*d with d = 1-u)

def to_local(pw): return g.TURN.inverted() @ ((V(pw) - g.E0) / S)

def cam_space(cam, pw):
    """Object position in camera coordinates (for the 'not pinned to the lens' assert)."""
    return cam.matrix_world.inverted() @ V(pw)

def depth(cam, pw):
    return -(cam.matrix_world.inverted() @ V(pw)).z

def visible(o):
    return (not o.hide_render) and max(o.scale) > 1e-6

def report(tag, d):
    print(tag, json.dumps(d, default=lambda x: list(x) if hasattr(x, '__len__') else float(x)))
