#!/usr/bin/env python3
"""Unit 6 v4b review measurements. One ffmpeg at a time, -threads 1, sequential."""
import hashlib, json, subprocess, sys
import numpy as np
from scipy import ndimage

ROOT = '/home/hatch/workspace/projects/section-zero-blender'
V4B = f'{ROOT}/unit6-ravi-v2/deliver/Unit-06-Ravi-v4b.mp4'
V4 = f'{ROOT}/unit6-ravi-v2/deliver/Unit-06-Ravi-v4.mp4'
W, H = 1280, 720
out = {}

def stream(args, pix, w=W, h=H):
    """Yield frames (1-based n, array) from one ffmpeg rawvideo stream."""
    ch = 1 if pix == 'gray' else 3
    p = subprocess.Popen(['ffmpeg', '-threads', '1', '-v', 'error'] + args +
                         ['-f', 'rawvideo', '-pix_fmt', pix, '-'], stdout=subprocess.PIPE)
    n = 0
    while True:
        b = p.stdout.read(w * h * ch)
        if len(b) < w * h * ch:
            break
        n += 1
        a = np.frombuffer(b, np.uint8)
        yield n, (a.reshape(h, w) if ch == 1 else a.reshape(h, w, 3))
    p.wait()

# ---- 1. Axes exit: axis-column lit px + frame diff, v4b and v4, f540-700 ----
for tag, film in [('v4b', V4B), ('v4', V4)]:
    lit, diffs, prev = {}, {}, None
    for n, fr in stream(['-i', film, '-vf', "select='between(n,539,699)'", '-fps_mode', 'passthrough'], 'gray'):
        f = n + 539  # 1-based frame number
        col = fr[380:550, 636:646]
        lit[f] = int((col > 80).sum())
        if prev is not None:
            d = np.abs(fr.astype(int) - prev.astype(int))
            diffs[f] = dict(mean=round(float(d.mean()), 3), gt12=int((d > 12).sum()), max=int(d.max()))
        prev = fr.copy()
    out[f'axes_{tag}'] = dict(lit=lit, diffs=diffs)
    print(tag, 'axis lit px (col x636-645,y380-550,>80):',
          {f: lit[f] for f in range(556, 601, 2)}, {f: lit[f] for f in (620, 665, 669, 670, 671, 672, 680)})
    steps = [(abs(lit[f] - lit[f - 1]), f) for f in range(578, 681)]
    print(tag, 'max 1-frame lit step f578-680:', max(steps), 'diff gt12 f665-675:',
          {f: diffs[f]['gt12'] for f in range(665, 676)})

# ---- 2. Head growth f1-40 (v4b, rgb) + f380-470 steadiness ----
def head_areas(fr, region=None):
    a = fr.astype(int)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    sat = a.max(axis=2) - a.min(axis=2)
    res = {}
    for name, m in [('teal', (G > B + 10) & (sat > 50)), ('blue', (B > G + 10) & (sat > 50))]:
        if region:
            mm = np.zeros_like(m); y0, y1, x0, x1 = region; mm[y0:y1, x0:x1] = m[y0:y1, x0:x1]; m = mm
        lab, nl = ndimage.label(m)
        if nl == 0:
            res[name] = (0, 0); continue
        sizes = ndimage.sum(m, lab, range(1, nl + 1))
        i = int(np.argmax(sizes)) + 1
        res[name] = (int(sizes.max()), int((lab == i).sum(axis=1).max()))
    return res

growth = {}
for n, fr in stream(['-i', V4B, '-vf', "select='between(n,0,39)'", '-fps_mode', 'passthrough'], 'rgb24'):
    growth[n] = head_areas(fr, region=(495, 545, 640, 715))
out['growth_f1_40'] = growth
for name in ('teal', 'blue'):
    areas = [growth[f][name][0] for f in range(1, 41)]
    widths = [growth[f][name][1] for f in range(1, 41)]
    steps = [100 * (areas[i] - areas[i - 1]) / areas[i - 1] for i in range(1, 40)]
    print(f'growth {name}: area f1 {areas[0]} f30 {areas[29]} f40 {areas[39]} '
          f'max step {max(steps, key=abs):.2f}% at f{int(np.argmax(np.abs(steps))) + 2} widths {widths}')

steady = {}
for n, fr in stream(['-i', V4B, '-vf', "select='between(n,379,469)'", '-fps_mode', 'passthrough'], 'rgb24'):
    steady[n + 379] = head_areas(fr)
out['steady_f380_470'] = steady
for name in ('teal', 'blue'):
    areas = [steady[f][name][0] for f in range(380, 471)]
    widths = [steady[f][name][1] for f in range(380, 471)]
    steps = [abs(100 * (areas[i] - areas[i - 1]) / areas[i - 1]) for i in range(1, len(areas))]
    print(f'f380-470 {name}: area {min(areas)}-{max(areas)} max step {max(steps):.2f}% '
          f'width min/med/max {min(widths)}/{int(np.median(widths))}/{max(widths)}')

# ---- 3. v4b vs v4 frame-by-frame diff (one ffmpeg, blend difference) ----
diff = {}
for n, fr in stream(['-i', V4B, '-i', V4, '-filter_complex',
                     '[0:v][1:v]blend=all_mode=difference'], 'gray'):
    diff[n] = dict(mean=round(float(fr.mean()), 4), max=int(fr.max()),
                   gt8=int((fr > 8).sum()), gt32=int((fr > 32).sum()))
out['diff_v4b_v4'] = diff
print('diff frames', len(diff))
for label, rng in [('f1-40', range(1, 41)), ('f41-559', range(41, 560)),
                   ('f560-680', range(560, 681)), ('f681-2346', range(681, 2347)),
                   ('pause f386-431', range(386, 432)), ('f547', [547]), ('f1830', [1830]), ('f2346', [2346])]:
    worst = max(rng, key=lambda f: diff[f]['mean'])
    print(f'diff {label}: worst f{worst} {diff[worst]}  max-of-max {max(diff[f]["max"] for f in rng)}')

# ---- 4. Whole-unit one-frame pop scan (v4b) ----
buf, pops, n = [], [], 0
for n, fr in stream(['-i', V4B], 'gray'):
    buf.append(fr.astype(np.int16))
    if len(buf) > 3:
        buf.pop(0)
    if len(buf) == 3:
        a, c, d = buf
        pop = (np.abs(c - a) > 12) & (np.abs(c - d) > 12) & ~(np.abs(d - a) > 12)
        k = int(pop.sum())
        if k >= 25:
            lab, nl = ndimage.label(ndimage.binary_dilation(pop, iterations=2))
            sizes = ndimage.sum(pop, lab, range(1, nl + 1))
            i = int(np.argmax(sizes)) + 1
            sl = ndimage.find_objects(lab == i)[0]
            pops.append(dict(frame=n - 1, pop_px=k, biggest=int(sizes.max()),
                             bbox=[int(sl[1].start), int(sl[0].start), int(sl[1].stop), int(sl[0].stop)]))
out['popscan_v4b'] = dict(frames=n, pops=pops)
print('popscan frames', n, 'pop frames >=25px', len(pops))
for q in sorted(pops, key=lambda q: -q['biggest'])[:20]:
    print(' pop', q)
print('pop px in f395-459:', sum(q['pop_px'] for q in pops if 395 <= q['frame'] <= 459))

# ---- 5. Audio PCM hash v4b vs v4 ----
for tag, film in [('v4b', V4B), ('v4', V4)]:
    p = subprocess.Popen(['ffmpeg', '-threads', '1', '-v', 'error', '-i', film,
                          '-map', '0:a', '-f', 's16le', '-'], stdout=subprocess.PIPE)
    h, total = hashlib.sha256(), 0
    while True:
        b = p.stdout.read(1 << 20)
        if not b:
            break
        h.update(b); total += len(b)
    p.wait()
    out[f'audio_{tag}'] = dict(sha256=h.hexdigest(), bytes=total)
    print('audio', tag, h.hexdigest()[:16], total, 'bytes')

json.dump(out, open(f'{ROOT}/unit6-ravi-v2/review-v4b/work/results.json', 'w'), indent=1, default=str)
print('done')
