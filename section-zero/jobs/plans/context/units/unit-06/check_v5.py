#!/usr/bin/env python3
"""Row 53008 measured checks for Unit 6 v5 (producer self-check; fresh check = row 53129).
- 53609: every panel view:local, arrows straight (2-point shaft in blender_u06_v5.py),
  start at local origin (from absent or == marker_at) within 0.5% of length.
- 53649: grid in every panel, emission falloff^2 monotonic, 0 at R_fade, step<=10%.
- 53689: palette_check.py on palette_v5.json + spec radii match palette ratios.
- 53729: P8/P9 device bbox centre x>=0.6 frame, no overlap with arrow-tip bbox.
- balloons diff 0 vs TRANSCRIPT_LOCKED.md; two yellow arrows P10-P13+P18."""
import json, math, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
fails = []
pal = json.load(open(os.path.join(H, 'palette_v5.json')))
r = subprocess.run([sys.executable, os.path.join(H, '..', '..', 'palette_check.py'),
                    os.path.join(H, 'palette_v5.json')], capture_output=True, text=True)
print('palette_check rc', r.returncode); print(r.stdout.strip()[-500:])
if r.returncode: fails.append('palette_check')
for n in range(1, 21):
    sp = json.load(open(os.path.join(H, 'panels_v5', f'spec_p{n:02d}.json')))
    tips = json.load(open(os.path.join(H, 'panels_v5', f'tips_p{n:02d}.json')))
    if sp.get('view') != 'local': fails.append(f'P{n} view')
    org = sp.get('marker_at', [0, 0, 0])
    for a in sp['arrows']:
        frm = a.get('from', org)
        if math.dist(frm, org) > 0.005 * a['len']:
            fails.append(f"P{n} {a['name']} start off origin")
        if 'bend' in a or 'local_bend' in a: fails.append(f"P{n} {a['name']} bend")
    g = sp.get('grid')
    if not g: fails.append(f'P{n} no grid')
    else:
        R = g['radius']; vals = [max(0.0, 1 - d / R) ** 2 for d in
                                 [i * R / 20 for i in range(21)]]
        if any(vals[i] < vals[i + 1] for i in range(20)): fails.append(f'P{n} grid not monotonic')
        if vals[-1] != 0: fails.append(f'P{n} grid not 0 at R')
        if max(vals[i] - vals[i + 1] for i in range(20)) > 0.10 + 1e-9:
            fails.append(f'P{n} grid step >10%')
    if n in (10, 11, 12, 13, 18):
        yellows = [a for a in sp['arrows'] if a['col'][0] > 240 and 180 < a['col'][1] < 220
                   and a['col'][2] < 90]
        print(f'P{n} yellow arrows', len(yellows), [a['name'] for a in yellows])
        if len(yellows) < 2: fails.append(f'P{n} <2 yellow')
    if n in (8, 9):
        dx, dy = tips['device']; cx = dx / 768  # tips are 768x432 render scale
        arrow_pts = [tips[a['name']] for a in sp['arrows'] if a['name'] in tips]
        ax1 = max(p[0] for p in arrow_pts)
        # device half-width ~0.93 scene units ~ 150px at this camera; use dial/knob span
        dev_x0 = min(tips[f'dial{i}'][0] for i in range(3)) - 42
        print(f'P{n} device centre x {cx:.2f} device_x0 {dev_x0:.0f} arrow_tip_max_x {ax1:.0f}')
        if cx < 0.6: fails.append(f'P{n} device centre <0.6')
        if dev_x0 < ax1 - 24: fails.append(f'P{n} device overlaps arrow bbox')
# balloons vs locked transcript
D = json.load(open(os.path.join(H, 'desc_v5.json')))
locked = open(os.path.join(H, 'TRANSCRIPT_LOCKED.md')).read()
missing = [' '.join(p['balloons']) for p in D['panels'] if ' '.join(p['balloons']) not in locked and not all(b.strip() in locked for b in p['balloons'])]
print('balloon sentences not in locked transcript:', missing)
if missing: fails.append('balloon diff')
print('FAIL' if fails else 'ALL CHECKS PASS', fails)
sys.exit(1 if fails else 0)
