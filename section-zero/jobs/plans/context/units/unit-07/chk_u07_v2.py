"""Search seed + camera for the Unit 7 v2 local space (see spec_u07_v2.py doc). Prints the best and writes chk_u07_v2.json."""
import os, sys, json, importlib, math, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
import camfit_u07_v2 as CF
best = None
for seed in range(1300, 1340):
  for az_ in (-110, -95, -80, -65, -50):
    for el in (18, 28, 38):
      for dist in (4.6, 5.4):
        os.environ['U07_SEED'] = str(seed)
        look = np.array([1.75, 0.0, 0.1]); a, e = math.radians(az_), math.radians(el)
        loc = look + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
        cam = {'loc': list(loc), 'look': list(look), 'lens': 36}; os.environ['U07_CAM'] = json.dumps(cam)
        import spec_u07_v2 as S; importlib.reload(S); pen = 0; gaps = []; pairs = []
        for h in (0, 1):
          D = [np.array(x) for x in S.dirs(h)]; tips = np.array([d * l for d, l in zip(D, S.LEN)]); p = CF.proj(tips, loc, look, 36)
          pen += max(0, 150 - p[:, 0].min()) + max(0, p[:, 0].max() - 1230) + max(0, 60 - p[:, 1].min()) + max(0, p[:, 1].max() - 670)
          ang = min(math.degrees(math.acos(min(1, abs(d @ ((t - loc) / np.linalg.norm(t - loc)))))) for d, t in zip(D, tips)); pen += max(0, 32 - ang) * 10
          close = sum(1 for i, j in itertools.combinations(range(13), 2) if {i, j} != {0, 8} and np.linalg.norm(p[i] - p[j]) < 28); pen += close * 8
          gaps.append(min(np.linalg.norm(p[i] - p[j]) for i, j in itertools.combinations(range(13), 2) if {i, j} != {0, 8})); pairs.append(np.linalg.norm(p[0] - p[8]))
        pen += max(0, pairs[0] - 55) + max(0, 14 - pairs[0]) * 3 + max(0, 110 - pairs[1]); sc = min(gaps) - pen
        if best is None or sc > best[0]: best = (round(sc, 1), seed, cam, [round(x) for x in gaps], [round(x) for x in pairs], round(pen, 1))
print(best); json.dump({'seed': best[1], 'cam': best[2]}, open('chk_u07_v2.json', 'w'))
