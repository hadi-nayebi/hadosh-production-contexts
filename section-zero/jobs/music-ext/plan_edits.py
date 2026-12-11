#!/usr/bin/env python3
"""MUSIC-EXT planning: choose bar-line edit lists per unit from the score's bar self-similarity (bars_S.npy).
Light CPU (numpy DP over ~75 bars). Jump from the END of bar b to the START of bar a costs (1 - seam(a,b)) + JUMP;
seam(a,b) = mean(S[a, b+1], S[a-1, b]) (1-based bars): the bar we land on resembles the bar that would have followed,
and the bar before the landing resembles the bar we leave (self-similarity loop points, as in beat-similarity
remixing / Foote 2000). Jumps prefer phrase boundaries (a = 1 mod 4, b = 0 mod 4); others cost +PHR.
Bars >= 69 (the score's outro + tail) are reserved for the ending.
"""
import json, sys
import numpy as np
S = np.load(sys.argv[1]); n = 68              # playable body bars 1..68
JUMP, PHR, REV = 0.25, 0.6, 0.15
def seam(a, b):
    s = []
    if b < S.shape[0]: s.append(S[a - 1, b])
    if a >= 2: s.append(S[a - 2, b - 1])
    return float(np.mean(s))
def plan(first_bar, nbars, end_pref=None, lo=1, hi=68):
    global n
    n = hi
    # DP over (step, bar): best cost; path reconstruct. step i plays bar `bar` as the i-th bar of the unit.
    INF = 1e9; C = np.full((nbars, 69), INF); P = {}
    C[0, first_bar] = 0
    for i in range(1, nbars):
        for b in range(lo, n + 1):
            if C[i - 1, b] >= INF: continue
            if b + 1 <= n and C[i - 1, b] < C[i, b + 1]: C[i, b + 1] = C[i - 1, b]; P[(i, b + 1)] = b
            for a in range(lo, n + 1):
                if a == b + 1: continue
                c = C[i - 1, b] + JUMP + (1 - seam(a, b)) + (0 if (a % 4 == 1 and b % 4 == 0) else PHR) + (REV if a <= b else 0)
                if c < C[i, a]: C[i, a] = c; P[(i, a)] = b
    i = nbars - 1
    if end_pref:
        b = min(range(lo, n + 1), key=lambda b: C[i, b] + (0 if b % 4 == 0 else 5))
    else:
        b = int(np.argmin(C[i]))
    seq = [b]
    while i > 0: b = P[(i, b)]; seq.append(b); i -= 1
    seq = seq[::-1]
    segs = []; s0 = seq[0]
    for k in range(1, len(seq)):
        if seq[k] != seq[k - 1] + 1: segs.append([s0, seq[k - 1]]); s0 = seq[k]
    segs.append([s0, seq[-1]])
    joins = [round(seam(segs[k + 1][0], segs[k][1]), 3) for k in range(len(segs) - 1)]
    return segs, joins, round(float(C[nbars - 1, seq[-1]]), 3)
units = {'U05': (1, 54, 1, 44), 'U06': (45, 18, 45, 64), 'U07': (13, 30, 9, 44)}
out = {}
for u, (fb, nb, lo, hi) in units.items():
    segs, joins, cost = plan(fb, nb, True, lo, hi)
    out[u] = {'first_bar': fb, 'bars': nb, 'segments': segs, 'join_seams': joins, 'cost': cost}
out['seams_fixed'] = {'U04tail 68->53': round(seam(53, 68), 3), 'E2 64->61': round(seam(61, 64), 3),
                      'U04->U05 68->1': round(seam(1, 68), 3), 'U07->U08 ->1': None, 'U08 8->64': round(seam(64, 8), 3),
                      'U08 8->65': round(seam(65, 8), 3), 'old 212 jump 60->57': round(seam(57, 60), 3)}
for u in ('U05', 'U06'):
    pass
out['unit_boundary_seams'] = {
    'U05->U06': round(seam(45, out['U05']['segments'][-1][1]), 3),
    'U06->U07': round(seam(13, out['U06']['segments'][-1][1]), 3),
    'U07->U08': round(seam(1, out['U07']['segments'][-1][1]), 3)}
print(json.dumps(out, indent=1))
