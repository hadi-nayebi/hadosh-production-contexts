"""Feasibility of one continuous camera through the key frames (straight-line estimate between consecutive frames).

Reads measure.json (written by run.py). For each leg: time, travel, mean speed, a speed-over-world rate against the
nearer of the two frames' nearest-surface proxy (min of camera height and 0.6 x the aim distance), and the heading
and pitch change per second. Caps quoted from shot plan 2.5 (lateral 0.5/s, axial 0.7/s, tracking 1.4/s; yaw 8 deg/s).
Run: python3 path_check.py  -> prints a markdown table
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, '..', 'measure.json')))
NEAR = {  # nearest surface in view at each key frame (m), where the proxy would mislead
    'KF01': 5.5, 'KF11': 5.5, 'KF12': 5.5, 'KF13': 5.5, 'KF14': 5.5, 'KF34': 6.0, 'KF35': 5.5,
    'KF24': 0.7, 'KF25': 3.0, 'KF26': 3.0, 'KF27': 3.5, 'KF28': 2.5, 'KF29': 3.0,
    'KF02': 18.0, 'KF36': 18.0, 'KF23': 18.0, 'KF30': 45.0, 'KF10': 55.0, 'KF15': 45.0,
    'KF03': 40.0, 'KF09': 300.0, 'KF18': 450.0,
}
def secs(t):
    m, s = t.split(':'); return int(m) * 60 + float(s)
keys = sorted(M)
rows = []
for a, b in zip(keys[:-1], keys[1:]):
    A, B = M[a], M[b]
    dt = secs(B['t']) - secs(A['t'])
    d = math.dist(A['pos'], B['pos'])
    v = d / dt
    near = min(NEAR.get(a, max(A['height'], 5)), NEAR.get(b, max(B['height'], 5)))
    dh = (B['bearing'] - A['bearing'] + 540) % 360 - 180
    dp = B['pitch'] - A['pitch']
    hratio = max(A['height'], 1) / max(B['height'], 1)
    ln = abs(math.log(hratio)) / dt
    rows.append((a, b, dt, d, v, v / near, dh / dt, dp / dt, ln))
print('| Leg | dt s | travel m | mean m/s | rate /s vs nearest | heading deg/s | pitch deg/s | log-height /s |')
print('|---|---|---|---|---|---|---|---|')
for r in rows:
    print('| %s->%s | %.1f | %.0f | %.0f | %.2f | %+.1f | %+.1f | %.2f |' % r)
