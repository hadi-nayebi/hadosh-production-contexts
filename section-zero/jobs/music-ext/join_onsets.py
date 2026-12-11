#!/usr/bin/env python3
"""Beat-level grid check at join points: for each source bar B, onset-peak offsets (ms) of the 8 beats before and the
8 beats after B's downbeat (search +-60 ms around each grid beat, spectral-flux onset envelope, 2 ms resolution).
PASS when |median| <= 10 ms. Run through tools/render_slot.sh.   python3 join_onsets.py SCORE grid.json OUT.json"""
import sys, json, subprocess
import numpy as np
from scipy.signal import stft
score, gridf, outf = sys.argv[1:4]; g = json.load(open(gridf)); SR = 24000
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', score, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32)
f, t, Z = stft(x, SR, nperseg=512, noverlap=512 - 48); M = np.log1p(1000 * np.abs(Z))
fl = np.maximum(0, np.diff(M, axis=1)).sum(0); tt = t[1:]; fl = np.maximum(fl - np.convolve(fl, np.ones(64) / 64, 'same'), 0)
res = {}
for B in [1, 13, 30, 37, 45, 53, 57, 59, 61, 65, 69, 7, 9]:
    c = g['downbeat_s'] + (B - 1) * g['bar_s']; offs = []
    for j in range(-8, 8):
        bt = c + j * g['beat_s']
        if bt < 0.05: continue
        w = (tt > bt - 0.06) & (tt < bt + 0.06)
        if w.sum(): offs.append(float((tt[w][np.argmax(fl[w])] - bt) * 1000))
    res[B] = {'source_downbeat_s': round(c, 3), 'beats': len(offs), 'median_ms': round(float(np.median(offs)), 1),
              'iqr_ms': [round(float(np.percentile(offs, 25)), 1), round(float(np.percentile(offs, 75)), 1)],
              'pass': abs(float(np.median(offs))) <= 10}
json.dump(res, open(outf, 'w'), indent=1); print(json.dumps(res))
