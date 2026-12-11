#!/usr/bin/env python3
"""P001 PLN B021-025 v2.2 row #2 (JSON-P): pulse shape 0.10/0.15/0.20, peaks 20 ms before the waveform onsets (PLN §5b).
player pulse(): peak at at + attack. numbers /n/ 127.810 -> at 127.640; galleon /g/ 150.597 -> at 150.427;
yacht /j/ 158.380 -> at 158.210 (new signal on motor-yacht scale)."""
import json, sys
FP = sys.argv[1] + '/system/scenes/section-zero/b021-025.json'; f = json.load(open(FP))
S, C = f['signals'], f['cues']
assert C == {'say-numbers-b021': 127.825, 'say-galleon-b024': 150.58}, C
C['say-numbers-b021'] = 127.640; C['say-galleon-b024'] = 150.427; C['say-yacht-b025'] = 158.210
for k, onset, word in (('pulse-numbers-b021', 127.810, 'NUM-bers /n/'), ('pulse-galleon-b024', 150.597, 'GAL-leon /g/ burst')):
    S[k].update(amount=0.10, attack=0.15, release=0.20,
                mention=f'{k[6:-5]}: "{word}" waveform onset {onset:.3f} (observe/PULSE_ONSETS_B021-035.md)',
                sync=f'peak = at + attack = {C["say-" + k[6:]] + 0.15:.3f}, {round((C["say-" + k[6:]] + 0.15 - onset) * 1000)} ms vs onset')
S['pulse-yacht-b025'] = {'type': 'pulse', 'at': 'say-yacht-b025', 'amount': 0.10, 'attack': 0.15, 'release': 0.20,
    'mention': 'B025: "yacht" /j/ waveform onset 158.380 (observe/PULSE_ONSETS_B021-035.md)',
    'sync': 'peak = at + attack = 158.360, -20 ms vs onset'}
idx = {}
def walk(n):
    idx[n['id']] = n
    for c in n.get('children', []) or []: walk(c)
for v in f['nodes'].values():
    for s in v: walk(s)
y = idx['motor-yacht']['tracks']; sc = y['scale']
assert isinstance(sc, list), 'motor-yacht scale already has a base/add form'
y['scale'] = {'base': sc, 'add': [{'signal': 'pulse-yacht-b025', 'out': 'scale', 'gain': 1}]}
assert any(a.get('signal') == 'pulse-numbers-b021' for a in idx['tag-galleon']['tracks']['scale']['add'])
assert any(a.get('signal') == 'pulse-galleon-b024' for a in idx['galleon']['tracks']['scale']['add'])
open(FP, 'w').write(json.dumps(f, ensure_ascii=False, indent=1) + '\n'); print('ok', C)
