#!/usr/bin/env python3
"""Splice clip windows 251-750 and 2751-3236 into A/B/C -> deliver/Unit-05-Ravi-v7-{A,B,C}b.mp4.
Verify: framemd5 outside windows identical to original, audio identical, picture identical
across A/B/C, 3236f, loudness, join 5->6 vs Unit 6 v5 f1 pixel diff."""
import sys, json, tempfile, subprocess
from pathlib import Path
R = Path.home() / 'workspace/projects/section-zero-blender'
sys.path.insert(0, str(R / 'tools'))
import fastedit as fe
U = R / 'unit5-ravi-v2'
WINDOWS = [(251, 751, U/'project/u5-land/clip-251-750.mp4'),
           (2751, 3237, U/'project/u5-land/clip-2751-3236.mp4')]
rep = {}
for V in 'ABC':
    orig = U/f'deliver/Unit-05-Ravi-v7-{V}.mp4'
    dest = U/f'deliver/Unit-05-Ravi-v7-{V}b.mp4'
    assert not dest.exists(), dest
    cur = orig
    for i, (k1, k2, clip) in enumerate(WINDOWS):
        assert fe.nframes(clip) == k2 - k1, (clip, fe.nframes(clip), k2-k1)
        out = dest if i == len(WINDOWS)-1 else U/f'project/u5-land/tmp-{V}-step{i}.mp4'
        if out.exists(): out.unlink()
        with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
            fe.splice(cur, clip, k1, k2, 3236, out, tmp)
        cur = out
    # verify outside both windows + audio vs original
    a, b = fe.framemd5(orig), fe.framemd5(dest)
    assert len(a) == len(b) == 3236
    outside = [i for i in range(3236) if not any(k1-1 <= i < k2-1 for k1, k2, _ in WINDOWS)]
    diff_out = sum(1 for i in outside if a[i] != b[i])
    rep[V] = dict(frames=len(b), diff_outside=diff_out,
                  audio_identical=fe.audio_md5(orig) == fe.audio_md5(dest),
                  picture_md5=__import__('hashlib').md5(''.join(b).encode()).hexdigest())
    print(V, rep[V], flush=True)
assert len({rep[V]['picture_md5'] for V in 'ABC'}) == 1, 'picture differs across A/B/C'
for V in 'ABC':
    dest = U/f'deliver/Unit-05-Ravi-v7-{V}b.mp4'
    out = subprocess.run(['ffmpeg','-nostats','-i',str(dest),'-af','loudnorm=print_format=summary','-f','null','-'],
                         capture_output=True, text=True).stderr
    rep[V]['loudness'] = [l.strip() for l in out.splitlines() if 'Input Integrated' in l or 'Input True Peak' in l]
    print(V, rep[V]['loudness'])
# join 5->6: last frame of Ab vs Unit 6 v5 f1, and old A last vs same
def frame(mp4, n, png):
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(mp4),'-vf',f"select='eq(n\\,{n})'",
                    '-fps_mode','passthrough','-frames:v','1',str(png)], check=True)
u6 = R/'unit6-ravi-v2/deliver/Unit-06-Ravi-v5.mp4'
frame(u6, 0, U/'project/u5-land/proof/u6-f1.png')
frame(U/'deliver/Unit-05-Ravi-v7-Ab.mp4', 3235, U/'project/u5-land/proof/u5b-last.png')
frame(U/'deliver/Unit-05-Ravi-v7-A.mp4', 3235, U/'project/u5-land/proof/u5-last.png')
from PIL import Image
import numpy as np
def cmp(p, q):
    a = np.asarray(Image.open(p).convert('RGB'), float); b = np.asarray(Image.open(q).convert('RGB'), float)
    d = np.abs(a-b)
    return dict(mean_luma_a=round(float(a.mean()),2), mean_luma_b=round(float(b.mean()),2),
                mean_absdiff=round(float(d.mean()),3), pct_gt10=round(float((d.max(2)>10).mean()*100),3))
rep['join_old'] = cmp(U/'project/u5-land/proof/u5-last.png', U/'project/u5-land/proof/u6-f1.png')
rep['join_new'] = cmp(U/'project/u5-land/proof/u5b-last.png', U/'project/u5-land/proof/u6-f1.png')
print('join old', rep['join_old']); print('join new', rep['join_new'])
(U/'project/u5-land/splice-report.json').write_text(json.dumps(rep, indent=1))
ok = all(rep[V]['diff_outside'] == 0 and rep[V]['audio_identical'] for V in 'ABC')
print('SPLICE', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
