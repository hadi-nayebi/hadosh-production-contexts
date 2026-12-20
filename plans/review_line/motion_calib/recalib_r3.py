#!/usr/bin/env python3
"""Re-analyse the already-captured calibration frames with the current motion_check.py (no new capture).
live 9eddaca B048-B050: ~/workspace/scratch/motion/live-u4u5 (frames 9540-10365 @30, dom2.json from the old probe)
U1 control 1.0-6.0 s:   ~/workspace/scratch/motion/live-u1-control
Subject for live = MOVES.json moves[0].calibration_live_9eddaca.subject (old per-beat picture nodes, no overlays)."""
import sys, json, os, collections, pathlib
H = os.path.expanduser('~'); RL = f'{H}/workspace/goals/section-zero-polish-through-language-space/hidden_files/review_line'
sys.path.insert(0, RL); import motion_check as mc
OUT = pathlib.Path(RL) / 'motion_calib'; LIVE_SYS = f'{H}/workspace/scratch/motion/live/section-zero/muse-polish/system'
mv = json.load(open(f'{RL}/MOVES.json'))['moves'][0]
runs = [('live-b048-b050', f'{H}/workspace/scratch/motion/live-u4u5', (322.935, 345.008, 'u4-push-u5-grow', mv['calibration_live_9eddaca']['subject'])),
        ('u1-control', f'{H}/workspace/scratch/motion/live-u1-control', (1.0, 6.0, 'u1-control', []))]
for name, d, move in runs:
    dom = json.load(open(d + '/dom2.json')); frames = sorted(map(int, dom))
    rows, fnd = mc.analyse(30, frames, dom, d, [move], 0.5, (), (), LIVE_SYS)
    mc.plot(rows, fnd, [move], str(OUT / f'{name}-plot.png'))
    fl = [f for f in fnd if f['fail']]; by = dict(collections.Counter(f['kind'] for f in fl))
    with open(OUT / f'{name}-report.md', 'w') as f:
        f.write(f'# motion_check R3 re-analysis: {name}\nframes {frames[0]}-{frames[-1]} ({len(frames)}) @30 from {d} (captured earlier, not re-captured)\n')
        f.write(f'move {move[2]} {move[0]}-{move[1]} s, subject {move[3] or "default (largest picture)"}\n\n**{"PASS" if not fl else "FAIL"}** {by}\n\n')
        f.write('| t (s) | kind | what |\n|---|---|---|\n')
        for x in fl: f.write(f'| {x["t"]:.3f}{"–%.3f" % x["t_end"] if x["t_end"] != x["t"] else ""} | {x["kind"]} | {x["what"]} |\n')
    print(name, 'PASS' if not fl else 'FAIL', by)
