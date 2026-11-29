#!/usr/bin/env python3
"""Automated motion and loudness checks on a rendered film (video-agnostic).

    python3 tools/qa.py film.mp4 [--video=review-u2.json]

Thresholds come from video.json "qa" (holdMax, seconds). Intended exceptions live in each unit's JSON "qa":
allowStill (designed stillness) and allowPops (e.g. stop-motion), in unit time with cues, so they follow retiming.
Hard cuts are listed (not failed) for the review gate's transition check.

Fails (exit 1) on:
  * frozen stretches: frame-to-frame change below a threshold for longer than
    holdMax seconds, outside the allowStill windows (intended stillness);
  * single-frame pops: a frame unlike both neighbours while they match each other.
Also prints integrated loudness and true peak (ffmpeg ebur128).
Needs ffmpeg and NumPy.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
path = args[0]
root = Path(__file__).resolve().parent.parent
vfile = root / opts.get('video', 'video.json')
video = json.loads(vfile.read_text())
qa = video.get('qa', {})
hold_max = qa.get('holdMax', 1.5)
allow = [tuple(w) for w in qa.get('allowStill', [])]       # film seconds (film-wide exceptions only)
allow_pops = [tuple(w) for w in qa.get('allowPops', [])]


def unit_time(u, v):
    """Time reference as the compiler's T(): number | cue name | [cue, offset]."""
    if isinstance(v, (int, float)): return float(v)
    if isinstance(v, str):
        if v not in u.get('cues', {}): raise SystemExit(f'qa: unknown cue {v!r} in unit {u.get("id")}')
        return unit_time(u, u['cues'][v])
    if isinstance(v, list) and len(v) == 2: return unit_time(u, v[0]) + float(v[1])
    raise SystemExit(f'qa: bad time {v!r} in unit {u.get("id")}')


# Designed exceptions live with the picture they excuse: each unit JSON's "qa" holds allowStill / allowPops windows in
# unit time (cues allowed), so they follow any retiming. Units play back to back (start = sum of earlier durations).
start, unit_spans = 0.0, []
for ref in video.get('units', []):
    if not ref.get('src'): continue
    u = json.loads((vfile.parent / ref['src']).read_text())
    for key, dest in (('allowStill', allow), ('allowPops', allow_pops)):
        for a, b in u.get('qa', {}).get(key, []):
            dest.append((start + unit_time(u, a), start + unit_time(u, b)))
    unit_spans.append((ref.get('id', u.get('id')), start, start + float(u['duration'])))
    start += float(u['duration'])
print('allowStill', [(round(a, 2), round(b, 2)) for a, b in allow], 'allowPops', [(round(a, 2), round(b, 2)) for a, b in allow_pops])
w, h = 160, 90
probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
num, den = map(int, probe.split('/')); fps = num / den
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
d = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2))
print(f'{len(frames)} frames @ {fps:.2f} fps, mean change {d.mean():.3f}')
problems = []
still = d < 0.08
i = 0
while i < len(still):
    if still[i]:
        j = i
        while j < len(still) and still[j]: j += 1
        a, b = i / fps, j / fps
        if b - a > hold_max and not any(a >= x - 0.3 and b <= y + 0.3 for x, y in allow):
            problems.append(f'frozen {a:.2f}-{b:.2f} s ({b - a:.2f} s)')
        i = j
    else:
        i += 1
# A pop is a frame unlike both neighbours while the neighbours match each other (out and back). A hard cut changes
# once and stays changed: it isn't a pop, but every cut is listed so the gate can check each one is connected (skill §5).
cuts = []
for k in range(1, len(frames) - 1):
    tk = k / fps
    out_, back, skip = d[k - 1], d[k], np.abs(frames[k + 1] - frames[k - 1]).mean()
    if out_ > 6 and back > 6 and skip < 0.35 * min(out_, back):
        if any(a <= tk <= b for a, b in allow_pops): continue
        problems.append(f'single-frame pop at {tk:.2f} s (change {out_:.1f} in, {back:.1f} out, {skip:.1f} across)')
for k in range(len(d)):
    lo_n = d[k - 1] if k else 0; hi_n = d[k + 1] if k + 1 < len(d) else 0
    if d[k] > 6 and d[k] > 3 * lo_n and d[k] > 3 * hi_n: cuts.append((k + 1) / fps)
for t in cuts:
    unit = next((n for n, a, b in unit_spans if a <= t < b), '?')
    print(f'hard cut at {t:.2f} s ({unit})')
lo = subprocess.run(['ffmpeg', '-v', 'info', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
summary = [l.strip() for l in lo.splitlines()[-12:] if any(k in l for k in ('I:', 'LRA:', 'Peak:'))]
print('loudness:', ' | '.join(summary))
for p in problems: print('PROBLEM', p)
print('PASS' if not problems else f'FAIL ({len(problems)} problems)')
sys.exit(1 if problems else 0)
