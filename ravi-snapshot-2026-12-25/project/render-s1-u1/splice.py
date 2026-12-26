#!/usr/bin/env python3
"""Splice re-rendered deltas into a COPY of the locked joined Units 1-2 film.

For each patched GOP range [g0,g1) (joined 0-based frame indices, g0/g1 keyframes of the locked file):
  locked decoded yuv420p + (FIX1 render - FINAL render) delta  -> x264 (same preset/profile/level as locked, low CRF)
Every other GOP is stream-copied from the locked file (segment muxer cuts exactly at keyframes).
Audio is stream-copied from the locked file.
Usage: splice.py OUT.mp4
"""
import json, os, subprocess, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
SRC = os.path.join(ROOT, 'units-01-02-final/Units-01-02-FINAL-v2.mp4')
HERE = os.path.join(ROOT, 'render-s1-u1')
U1OFF = 0; U2OFF = 1356
PATCHES = [  # g0,g1 (joined idx), fixdir, finaldir, unit offset, first,last unit frame changed (1-based)
    (0, 1250, os.path.join(ROOT, 'render-s1-u1/frames/fix'), os.path.join(ROOT, 'render-s1-u1/frames/final'), U1OFF, 81, 1121),
    (2856, 3106, os.path.join(ROOT, 'render-s1-u2/frames/fix'), os.path.join(ROOT, 'render-s1-u2/frames/final'), U2OFF, 1682, 1711),
]
only = os.environ.get('ONLY')  # 'u2' to build only the U2 patch (testing)
if only == 'u2': PATCHES = PATCHES[1:]
CRF = os.environ.get('CRF', '4')
out = os.path.abspath(sys.argv[1])
work = out + '.work'; os.makedirs(work, exist_ok=True)

def run(c, **k): print('+', ' '.join(c)[:200], flush=True); subprocess.run(c, check=True, **k)

# 1. cut locked video at every patch boundary (keyframes) -> segments
keys = json.load(open(os.path.join(HERE, 'keys.json')))
bounds = sorted({b for p in PATCHES for b in p[:2]} - {0})
for b in bounds: assert b in keys or b == 4104, ('not a keyframe', b)
cut = [b for b in bounds if b < 4104]
run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-map', '0:v', '-c', 'copy', '-f', 'segment', '-segment_frames', ','.join(map(str, cut)),
     '-reset_timestamps', '1', os.path.join(work, 'seg%02d.mp4')])
edges = [0] + cut + [4104]
segs = [(edges[i], edges[i + 1], os.path.join(work, 'seg%02d.mp4' % i)) for i in range(len(edges) - 1)]
# 2. encode patched segments
for g0, g1, fixd, find, off, a, b in PATCHES:
    raw = os.path.join(work, f'patch_{g0}.yuv')
    env = dict(os.environ, OFFSET=str(off))
    run(['python3', os.path.join(HERE, 'composite.py'), str(a), str(b), fixd, find, SRC, str(g0), str(g1 - g0), raw], env=env)
    enc = os.path.join(work, f'patch_{g0}.mp4')
    run(['nice', '-n', '10', 'ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1280x720', '-r', '30', '-i', raw,
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', CRF, '-profile:v', 'high', '-level', '3.1', '-threads', '2',
         '-x264-params', 'keyint=250:min-keyint=25:scenecut=0:open-gop=0:bframes=3', '-pix_fmt', 'yuv420p', enc])
    os.remove(raw)
    segs = [(s0, s1, enc if s0 == g0 else p) for s0, s1, p in segs]
# 3. concat (in-band SPS so differing x264 headers decode) + audio copy
lst = os.path.join(work, 'parts.txt')
open(lst, 'w').write(''.join(f"file '{p}'\n" for _, _, p in segs))
vid = os.path.join(work, 'video.mkv')
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-map', '0:v', '-c', 'copy',
     '-bsf:v', 'h264_mp4toannexb,dump_extra=freq=keyframe', vid])
run(['ffmpeg', '-v', 'error', '-y', '-fflags', '+genpts', '-r', '30', '-i', vid, '-i', SRC, '-map', '0:v:0', '-map', '1:a:0',
     '-c', 'copy', '-movflags', '+faststart', out])
json.dump({'segments': segs, 'patches': PATCHES, 'crf': CRF}, open(out + '.plan.json', 'w'), indent=1)
print('DONE', out)
