#!/usr/bin/env python3
"""Row 7182 CHECK: sample b8-numbers scale/brightness 25.5-27.0 s every
0.001 s (player pulse envelope: smoothstep rise over attack, settle over
release; peak at cue+attack; base keys smooth-interp approx).
Root must have exactly one scale maximum, at 26.185+-0.01, brightness flat."""
import json, pathlib, sys

def pulse_env(t, at, attack, release):
    dt = t - at
    if dt <= 0 or dt >= attack + release:
        return 0.0
    u = dt / attack if dt < attack else 1 - (dt - attack) / release
    return u * u * (3 - 2 * u)

def keys_val(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t <= tb:
            u = (t - ta) / (tb - ta)
            return va + (vb - va) * u * u * (3 - 2 * u)
    return keys[-1][1]

def load(root):
    b1 = json.load(open(pathlib.Path(root) / 'system/scenes/section-zero/b001-005.json'))
    b6 = json.load(open(pathlib.Path(root) / 'system/scenes/section-zero/b006-010.json'))
    nodes = {}
    def walk(o):
        if isinstance(o, dict):
            if o.get('id'):
                nodes[o['id']] = o
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(b1['nodes'])
    return nodes, b6

for label, root in [('pristine', sys.argv[1]), ('root', sys.argv[2])]:
    nodes, b6 = load(root)
    sig = b6['signals']['pulse-numbers-b007']
    at = b6['cues'][sig['at']]
    def track_val(track, t):
        if isinstance(track, (int, float)):
            return float(track)
        if isinstance(track, list):
            return keys_val(track, t)
        base = track['base']
        v = keys_val(base, t) if isinstance(base, list) else float(base)
        for a in track.get('add', []):
            s = b6['signals'][a['signal']]
            v += a.get('gain', 1) * s['amount'] * pulse_env(
                t, b6['cues'][s['at']], s['attack'], s['release'])
        return v
    tr = nodes['b8-numbers']['tracks']
    ts = [25.5 + i * 0.001 for i in range(1501)]
    scale = [(t, track_val(tr['scale'], t)) for t in ts]
    bright = [(t, track_val(tr['brightness'], t)) for t in ts]
    refl = [(t, track_val(nodes['numeral-reflection']['tracks']['scale'], t)) for t in ts]
    for name, s in [('scale', scale), ('brightness', bright), ('reflection-scale', refl)]:
        peak_t, peak_v = max(s, key=lambda x: x[1])
        # local maxima (strict, interior)
        loc = [s[i][0] for i in range(1, len(s) - 1)
               if s[i][1] > s[i - 1][1] and s[i][1] >= s[i + 1][1]
               and s[i][1] > s[0][1] + 1e-9]
        print(f'{label}: b8-numbers {name} peak {peak_v:.4f} at {peak_t:.3f} s, '
              f'local maxima {[round(x, 3) for x in loc]}')
        if label == 'root' and name == 'scale':
            assert len(loc) == 1 and abs(loc[0] - 26.185) <= 0.01, loc
            assert abs(peak_v - 1.14) < 0.001, peak_v
        if label == 'root' and name == 'brightness':
            assert peak_v == 1.0 and min(v for _, v in s) == 1.0
        if label == 'root' and name == 'reflection-scale':
            assert len(loc) == 1 and abs(loc[0] - 26.185) <= 0.01, loc
            assert abs(peak_v - 1.1) < 0.001, peak_v
    print(f'  pulse-numbers-b007: cue {sig["at"]}={at} attack {sig["attack"]} '
          f'amount {sig["amount"]} peak {at + sig["attack"]:.3f}')
print('CHECK OK')
