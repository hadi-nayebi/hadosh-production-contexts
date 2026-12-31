"""Round 4 composition by numbers: where each key frame's named subjects land on screen (px at 1920x1080), the
horizon line, and the cloud's screen box and share of the frame. Pure numpy. usage: python3 compose4.py [ids]"""
import sys, math, numpy as np
sys.path.insert(0, '/home/claude/q4/wt/studio/04-style/directions/scripts')
import keys4
W, H = 1920, 1080
CV = np.load('/home/claude/q4/wt/studio/04-style/directions/proof/bake/cloud_v4.npz')['V'][::23]
A = dict(herwin=(0, 55, 21.0), herroof=(0, 64, 27.0), stack=(-145, -797, 140), station=(-60, -806, 20), portoff=(-25, -453, 20),
         tower1=(5, 360, 125), tower2=(-250, 250, 104), lighthouse=(690, -1760, 40), dome=(-860, 200, 40), spire=(-1640, 150, 62),
         officewin=(-1351.5, -8, 8.6), cbase=(-3150, 900, 420), ctop=(-3150, 900, 1462), mouth=(40, 0, 0))
def cam(k):
    b, p = math.radians(k['bearing']), math.radians(k['pitch'])
    f = np.array([math.sin(b)*math.cos(p), math.cos(b)*math.cos(p), math.sin(p)])
    r = np.array([math.cos(b), -math.sin(b), 0.0]); u = np.cross(r, f)
    return np.array(k['pos']), f, r, u, k['lens']/36*W
def px(c, P):
    o, f, r, u, fpx = c; d = np.asarray(P, float) - o
    z = d @ f; return W/2 + (d @ r)/z*fpx, H/2 - (d @ u)/z*fpx, z
ids = [int(a) for a in sys.argv[1:]] or [k['id'] for k in keys4.KEYS]
for i in ids:
    k = keys4.BY_ID[i]; c = cam(k)
    hv = H/2 + math.tan(math.radians(k['pitch']))*c[4]
    u, v, z = px(c, CV); m = z > 0
    s = f"KF{i:02d} {k['fam']:10s} b{k['bearing']:6.1f} p{k['pitch']:5.1f} {k['lens']:3.0f}mm hor_v {hv:5.0f}"
    if m.any():
        s += f" cloud u[{u[m].min():.0f},{u[m].max():.0f}] v[{v[m].min():.0f},{v[m].max():.0f}]"
    print(s)
    out = []
    for n, P in A.items():
        uu, vv, zz = px(c, P)
        if zz > 0 and -200 < uu < W+200 and -200 < vv < H+200:
            out.append(f"{n}({uu:.0f},{vv:.0f},{zz:.0f}m)")
    print('    ' + ' '.join(out))
