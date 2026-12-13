"""Camera search for 'speed' panels (P8/P9): every arrow side-on (angle between arrow and view ray to its head >= amin),
all tips in frame, tips spread apart. Same lookat/lens maths as scene/preview."""
import json, math, sys, numpy as np
D = json.load(open('data_u05_v5.json')); W = D['words']; s = D['scale']
tips = {w['name']: np.array([w['size']*s, w['history']*s, w['speed']*s]) for w in W}
def proj(e, t, lens, p):
    f = t - e; f /= np.linalg.norm(f); u = np.array([0, 0, 1.]); x = np.cross(f, u); x /= np.linalg.norm(x); y = np.cross(x, f)
    sc = lens/36*1280; d = p - e; z = d @ f
    return 640 + (d@x)/z*sc, 360 - (d@y)/z*sc
def score(e, t, lens):
    amin = 180; P = {}
    for n, v in tips.items():
        ray = v - e; c = abs(ray @ v)/np.linalg.norm(ray)/np.linalg.norm(v); amin = min(amin, math.degrees(math.acos(min(1, c))))
        P[n] = proj(e, t, lens, v)
    inside = all(90 < x < 1190 and 70 < y < 650 for x, y in P.values())
    ds = min(math.dist(P[a], P[b]) for a in P for b in P if a < b)
    return amin, inside, ds, P
t = np.mean(list(tips.values()), axis=0); best = []
side = float(sys.argv[1]) if len(sys.argv) > 1 else 0   # preferred azimuth centre (deg)
for az in range(0, 360, 6):
  for el in range(10, 70, 5):
    for dist in (5.5, 6.5, 7.5):
      e = t + dist*np.array([math.cos(math.radians(el))*math.cos(math.radians(az)), math.cos(math.radians(el))*math.sin(math.radians(az)), math.sin(math.radians(el))])
      a, ins, ds, P = score(e, t, 35)
      if ins: best.append((min(a, 60) + min(ds, 80)*0.4, a, ds, az, el, dist, list(np.round(e, 3))))
best.sort(reverse=True)
for b in best[:12]: print([round(x, 1) if isinstance(x, float) else x for x in b[:6]], b[6])
print('target', list(np.round(t, 3)))
for n in (8, 9):
    sh = [x for x in json.load(open('../v4work/shots_u05_v4.json')) if x['panel'] == n][0]
    a, ins, ds, P = score(np.array(sh['eye']), np.array(sh['target']), sh['lens']); e = np.array(sh['eye']) - t
    print('v4 P%d' % n, round(a, 1), ins, round(ds, 1), 'az', round(math.degrees(math.atan2(e[1], e[0]))), 'el', round(math.degrees(math.asin(e[2]/np.linalg.norm(e)))))
