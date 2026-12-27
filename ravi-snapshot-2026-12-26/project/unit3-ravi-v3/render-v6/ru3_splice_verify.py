#!/usr/bin/env python3
"""Splice U3 picture 1251-4084 into v5 (stream copy, fastedit method), verify.
Head 1-1250 packets/decoded identical; audio identical; 1251-1392 content
unchanged (PSNR vs v5, re-encoded so not bit-identical)."""
import subprocess as sp, sys, json, hashlib, tempfile
from pathlib import Path
R = Path('/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0, str(R / 'tools'))
import fastedit as FE
orig = R / 'unit3-ravi-v3/deliver/Unit-03-Ravi-v5.mp4'
clip = R / 'unit3-ravi-v3/render-v6/picture-1251-4084.mp4'
out = R / 'unit3-ravi-v3/deliver/Unit-03-Ravi-v6.mp4'
assert clip.is_file() and not out.exists()
k1, k2, n = FE.window(orig, 1393, 4084)
print('WINDOW k1 k2 n', k1, k2, n, 'clip_frames', FE.nframes(clip))
assert (k1, k2, n) == (1251, 4085, 4084) and FE.nframes(clip) == k2 - k1
# print legibility frame f3012 from rendered clip (clip frame 3012-1251+1=1762)
sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-threads', '1', '-ss', str((3012-1251)/30),
        '-i', str(clip), '-frames:v', '1',
        str(R / 'unit3-ravi-v3/render-v6/proof/f3012.png')], check=True)
with tempfile.TemporaryDirectory(dir=str(clip.parent)) as tmp:
    pieces = FE.splice(orig, clip, k1, k2, n, out, tmp)
print('PIECES', pieces)
rep = FE.verify(orig, out, k1, k2, full=True)
print('VERIFY', json.dumps(rep))
# PSNR 1251-1392 (unchanged content, re-rendered/re-encoded)
psnr_file = R / 'unit3-ravi-v3/render-v6/psnr-1251-1392.txt'
sp.run(['ffmpeg', '-nostdin', '-threads', '2', '-i', str(out), '-i', str(orig),
        '-filter_complex',
        f"[0:v]trim=start_frame=1250:end_frame=1392,setpts=PTS-STARTPTS[a];"
        f"[1:v]trim=start_frame=1250:end_frame=1392,setpts=PTS-STARTPTS[b];"
        f"[a][b]psnr=stats_file={psnr_file}",
        '-f', 'null', '-'], check=True, capture_output=True)
import re
rows = [dict((k, float(v)) for k, v in re.findall(r'(\w+):([\d.]+|inf)', l))
        for l in open(psnr_file)]
rmse = [0.0 if r['mse_avg'] == 0 else r['mse_avg'] ** 0.5 for r in rows]
print('UNCHANGED_1251_1392 frames', len(rows), 'RMSE max %.2f mean %.2f' % (max(rmse), sum(rmse)/len(rmse)))
print('OUT', out, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest())
s = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_entries',
    'stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration',
    '-of', 'json', str(out)]))['streams']
print('PROBE', json.dumps(s))
assert rep['ok'] and rep['audio_identical']
print('RU3 SPLICE VERIFY PASS')
