#!/usr/bin/env python3
"""Row 7180 CHECK: sample b8-words scale every 0.01 s (player pulse envelope:
smoothstep rise over attack, settle over release; peak at cue+attack)."""
import json, pathlib, sys

def pulse_env(t, at, attack, release):
    dt = t - at
    if dt <= 0 or dt >= attack + release:
        return 0.0
    u = dt / attack if dt < attack else 1 - (dt - attack) / release
    return u * u * (3 - 2 * u)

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
    scale = nodes['b8-words']['tracks']['scale']
    def words_scale(t):
        if isinstance(scale, list):  # old base keys, smooth interp approx for peak location
            if t <= scale[0][0]:
                return scale[0][1]
            for (ta, va), (tb, vb) in zip(scale, scale[1:]):
                if t <= tb:
                    u = (t - ta) / (tb - ta)
                    return va + (vb - va) * u * u * (3 - 2 * u)
            return scale[-1][1]
        sig = b6['signals']['pulse-words-b007']
        at = b6['cues'][sig['at']]
        return scale['base'] + sig['amount'] * pulse_env(t, at, sig['attack'], sig['release'])
    samples = [(round(24.5 + i * 0.01, 2), words_scale(24.5 + i * 0.01)) for i in range(301)]
    peak_t, peak_v = max(samples, key=lambda x: x[1])
    n_at_peak = sum(1 for _, v in samples if v == peak_v)
    print(f'{label}: b8-words scale peak {peak_v:.4f} at {peak_t:.2f} s '
          f'(samples at peak: {n_at_peak})')
    if label == 'root':
        for name in ('pulse-words-b007', 'pulse-numbers-b007'):
            sig = b6['signals'][name]
            print(f'  {name}: cue {sig["at"]}={b6["cues"][sig["at"]]} attack {sig["attack"]} '
                  f'amount {sig["amount"]} peak {b6["cues"][sig["at"]] + sig["attack"]:.3f}')
        gap = (b6['cues']['say-numbers-b007'] + b6['signals']['pulse-numbers-b007']['attack']) - peak_t
        print(f'  numbers peak - words peak = {gap:.3f} s (>=0.5 required)')
        assert abs(peak_t - 25.565) <= 0.01 + 0.005, peak_t  # 0.01 sampling grid
        assert peak_v > 1.1249, peak_v  # exact peak 1.125 at 25.565, between 0.01 samples
        assert gap >= 0.5
print('CHECK OK')
