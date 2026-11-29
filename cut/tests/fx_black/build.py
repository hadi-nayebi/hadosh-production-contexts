#!/usr/bin/env python3
"""Negative test for tools/fx_black.mjs (STANDARDS A10; s-codex-043).

Film: 0.60 s at 30 fps. 0.00-0.30 s is a black shot (nothing drawn); 0.30-0.60 s is a lit shot (a mid-grey rect).
Stems (written like mix.py --stems, int32 mono at 48 kHz):
  black-offgrid/ : one effect only at 0.05-0.10 s (50 ms window k=1, between the old 0.1 s sampling points) -> must FAIL
  lit/           : the same effect at 0.40-0.45 s, over the lit shot -> must PASS
Run: python3 tests/fx_black/build.py  (from cut/); exit 1 if either case gives the wrong verdict.
"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent; root = here.parent.parent; SR = 48000; DUR = 0.60
v = json.loads((root / 'tests/frames/video.json').read_text())
v.update(title='A10 checker test (fx_black.mjs)', _about='Negative test for tools/fx_black.mjs; not part of the film.',
         units=[{'id': 'fx-black-test', 'src': 'unit.json'}])
v['standards']['fxBlack'] = json.loads((root / 'video.json').read_text())['standards']['fxBlack']
# post (grade, vignette, grain) and ambient stay as in a real film: the checker sees the frame as delivered
(here / 'video.json').write_text(json.dumps(v, indent=1))
(here / 'copy.json').write_text('{}')
unit = {'id': 'fx-black-test', 'title': 'black shot, then a lit shot', 'duration': DUR, 'copy': 'copy.json', 'assets': {}, 'cues': {},
        'camera': {'x': [[0, 500]], 'y': [[0, 281.25]], 'zoom': [[0, 1]]}, 'audio': [],
        'scenes': [{'id': 'black', 'time': [0, 0.30], 'nodes': []},
                   {'id': 'lit', 'time': [0.30, DUR], 'nodes': [{'id': 'grey', 'type': 'shape', 'shape': 'rect', 'at': [0, 0], 'size': [1000, 562.5],
                                                                 'fill': '#808080', 'time': [0.30, DUR], 'role': 'texture'}]}]}
(here / 'unit.json').write_text(json.dumps(unit, indent=1))

def stems(name, t0, t1):
    d = here / 'build' / name; d.mkdir(parents=True, exist_ok=True)
    n = int(DUR * SR); fx = np.zeros(n); i, j = int(t0 * SR), int(t1 * SR)
    fx[i:j] = 0.25 * np.sin(2 * np.pi * 1000 * np.arange(j - i) / SR)  # about -15 dBFS RMS, as in s-codex-043
    for b, x in {'fx': fx, 'voice': np.zeros(n)}.items():
        with wave.open(str(d / f'{b}.wav'), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(4); w.setframerate(SR); w.writeframes((x * 2147483647).astype(np.int32).tobytes())
    (d / 'stems.json').write_text(json.dumps({'sr': SR, 'duration': DUR, 'buses': ['fx', 'voice'], 'clips': []}))
    return d

ok = True
for name, (t0, t1), want in [('black-offgrid', (0.05, 0.10), 1), ('lit', (0.40, 0.45), 0)]:
    d = stems(name, t0, t1)
    r = subprocess.run(['node', 'tools/fx_black.mjs', '--stems', str(d), '--video', 'tests/fx_black/video.json'], cwd=root, capture_output=True, text=True)
    print(f'--- {name} (effect {t0:.2f}-{t1:.2f} s): exit {r.returncode}, want {want}\n' + r.stdout.strip() + ('\n' + r.stderr.strip() if r.stderr.strip() else ''))
    ok &= r.returncode == want
print('NEGATIVE TEST', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
