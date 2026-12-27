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


def make_w(A):  # copied verbatim in behaviour from origin-grid/grammar/u5_timemap.py
    xs = [float(p[0]) for p in A]; ys = [float(p[1]) for p in A]
    n = len(xs); d = [(ys[i+1]-ys[i])/(xs[i+1]-xs[i]) for i in range(n-1)]
    m = [d[0]] + [0.0]*(n-2) + [d[-1]]
    for i in range(1, n-1):
        m[i] = 0.0 if d[i-1]*d[i] <= 0 else 3*(xs[i+1]-xs[i-1]) / ((2*xs[i+1]-xs[i]-xs[i-1])/d[i-1] + (xs[i+1]+xs[i]-2*xs[i-1])/d[i])
    for i in range(n-1):
        if d[i] == 0: m[i] = m[i+1] = 0.0
    def w(gf):
        if gf <= xs[0]: return ys[0] + (gf - xs[0]) * d[0]
        if gf >= xs[-1]: return ys[-1] + (gf - xs[-1]) * d[-1]
        for i in range(n-1):
            if xs[i] <= gf <= xs[i+1]:
                h = xs[i+1]-xs[i]; t = (gf-xs[i])/h
                return ((2*t**3-3*t**2+1)*ys[i] + (t**3-2*t**2+t)*h*m[i] + (-2*t**3+3*t**2)*ys[i+1] + (t**3-t**2)*h*m[i+1])
    return w

W_DEFAULT = make_w(MAP['anchors'])
W_PREFIX = {p: make_w(a) for p, a in MAP['prefix_anchors'].items()}
# The joint is ONE world point per frame on the BEND STORY clock = the default map (arcs, heads, pins),
# which gives the brief's rest at O = v7 f1789-1958. The 'Common'/'Distant' prefix maps follow the camera
# (they kept the old screen-pinned fork on its pixel path through the 149 f line slot); once the common run
# and the joint light are rekeyed onto the world joint they take this clock too.
W_JOINT = W_DEFAULT

def t_of(gf, w=W_JOINT): return (w(gf) - 1) / 30.0

def ease(x): x = max(0., min(1., x)); return x*x*(3-2*x)

def u_joint(t):
    """World parameter along FAR->O: 0 = FAR, 1 = O. Same timing as base joint(): leaves FAR at BEGIN,
    reaches O at LOCAL, rests at O LOCAL..RETURN, back at FAR by WIDE. Eased in time, no camera."""
    if t <= BEGIN or t >= WIDE: return 0.0
    if t < LOCAL: return ease((t - BEGIN) / (LOCAL - BEGIN))
    if t <= RETURN: return 1.0
    return 1.0 - ease((t - RETURN) / (WIDE - RETURN))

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
