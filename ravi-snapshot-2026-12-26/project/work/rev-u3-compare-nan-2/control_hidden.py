import os, sys, shutil
sys.argv=['x']; import probes as P
dst = P.setup('c01h', os.path.join(P.ROOT, 'unit3-build/dump-gen'))
gh, gd = P.drawn(dst, 'gen'); K = {k: i for i, k in enumerate(gh['keys'])}
g0 = gh['frames'][0]
import numpy as np
cands = [n for n in gh['keys'] if gh['types'][n] in P.RENDERED and gd[:, K[n]].any() and (~gd[:, K[n]]).any()]
for name in [cands[0], 'Leader | galleon' if 'Leader | galleon' in cands else cands[-1]]:
    hid = np.nonzero(~gd[:, K[name]])[0]
    f = int(hid[0]) + g0
    P.probe(dst, 'c01 control %s NaN on hidden frame f%d' % (name, f), 'gen', 'mw', name, f, (1, 3), np.nan, 'PASS')
shutil.rmtree(dst)
print('SUMMARY', P.results)
