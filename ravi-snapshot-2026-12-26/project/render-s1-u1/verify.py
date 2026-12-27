#!/usr/bin/env python3
"""Verify a spliced film against the locked source. verify.py NEW.mp4 [plan.json]"""
import json, os, subprocess, sys, hashlib
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
SRC = os.path.join(ROOT, 'units-01-02-final/Units-01-02-FINAL-v2.mp4')
new = sys.argv[1]; plan = json.load(open(sys.argv[2] if len(sys.argv) > 2 else new + '.plan.json'))
W, H = 1280, 720; FS = W * H * 3 // 2
def frames(p):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-map', '0:v', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(FS)
        if len(b) < FS: break
        yield b
def amd5(p):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-map', '0:a', '-c', 'copy', '-f', 'md5', '-'], capture_output=True, text=True).stdout.strip()
def probe(p, s):
    return json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', s, '-show_entries', 'stream=nb_frames,duration,codec_name,profile,level,width,height,r_frame_rate', '-of', 'json', p], capture_output=True, text=True).stdout)['streams'][0]
patched = [(g0, g1, off, a, b) for g0, g1, _, _, off, a, b in plan['patches']]
res = {'src_video': probe(SRC, 'v'), 'new_video': probe(new, 'v'), 'src_audio': probe(SRC, 'a'), 'new_audio': probe(new, 'a')}
res['audio_md5_src'] = amd5(SRC); res['audio_md5_new'] = amd5(new); res['audio_identical'] = res['audio_md5_src'] == res['audio_md5_new']
outside_bad = []; in_gop_unchanged = []; changed = []; n = 0; steps = []
prevA = prevB = None
for i, (a, b) in enumerate(zip(frames(SRC), frames(new))):
    n += 1
    gop = next((p for p in patched if p[0] <= i < p[1]), None)
    if gop is None:
        if a != b: outside_bad.append(i)
    else:
        ya = np.frombuffer(a[:W * H], np.uint8).astype(int); yb = np.frombuffer(b[:W * H], np.uint8).astype(int)
        d = np.abs(ya - yb)
        uf = i + 1 - gop[2]
        rec = [i, uf, round(float(d.mean()), 3), int(d.max())]
        (changed if gop[3] <= uf <= gop[4] else in_gop_unchanged).append(rec)
    # seam: luma step between consecutive frames, new vs src
    if gop is not None or (prevA is not None and any(p[0] == i or p[1] == i for p in patched)):
        yb = np.frombuffer(b[:W * H], np.uint8).astype(int); ya = np.frombuffer(a[:W * H], np.uint8).astype(int)
        if prevB is not None:
            steps.append([i, round(float(np.abs(yb - prevB).mean()), 3), round(float(np.abs(ya - prevA).mean()), 3)])
    prevA = np.frombuffer(a[:W * H], np.uint8).astype(int); prevB = np.frombuffer(b[:W * H], np.uint8).astype(int)
nnew = sum(1 for _ in frames(new)) if False else None
res['frames_compared'] = n
res['framemd5_outside_patched_gops_identical'] = not outside_bad
res['outside_mismatch_count'] = len(outside_bad)
res['in_gop_unchanged_frames'] = {'count': len(in_gop_unchanged), 'max_luma_diff': max([r[3] for r in in_gop_unchanged] or [0]),
                                  'worst_mean': max([r[2] for r in in_gop_unchanged] or [0])}
res['changed_frames'] = {'count': len(changed), 'max_luma_diff': max([r[3] for r in changed] or [0])}
bs = [s for s in steps if any(s[0] in (p[0], p[1], p[0] + p[3] - 1 - p[0] + p[2] if False else -1) for p in patched)]
res['seam_steps_new_vs_src_max_excess'] = round(max([s[1] - s[2] for s in steps] or [0]), 3)
res['seam_worst'] = sorted(steps, key=lambda s: s[2] - s[1])[:1] + sorted(steps, key=lambda s: s[1] - s[2])[-3:]
json.dump(res, open(new + '.verify.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ('src_video', 'new_video', 'src_audio', 'new_audio')}, indent=1))
print('video', res['src_video'], res['new_video']); print('audio', res['src_audio']['duration'], res['new_audio']['duration'])
