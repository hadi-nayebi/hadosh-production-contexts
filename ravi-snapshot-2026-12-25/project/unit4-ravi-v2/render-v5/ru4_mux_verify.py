#!/usr/bin/env python3
"""Mux U4 v5 picture with v4c audio (kit VIDEO, audio copy), verify."""
import subprocess as sp, sys, json, hashlib
from pathlib import Path
R = Path('/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0, str(R / 'kit')); import encode as ENC
pic = R / 'unit4-ravi-v2/render-v5/picture-1-1962.mp4'
v4c = R / 'unit4-ravi-v2/deliver/Unit-04-Ravi-v4c.mp4'
out = R / 'unit4-ravi-v2/deliver/Unit-04-Ravi-v5.mp4'
assert pic.is_file() and not out.exists(), (pic, out)
sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-threads', '2', '-i', str(pic),
        '-i', str(v4c), '-map', '0:v', '-map', '1:a', *ENC.VIDEO, '-threads', '2',
        '-c:a', 'copy', *ENC.MUX, str(out)], check=True)
def probe(f):
    s = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_entries',
        'stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration',
        '-of', 'json', str(f)]))['streams']
    return s
def audio_md5(f):
    lines = sp.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(f), '-map', '0:a',
                             '-c', 'copy', '-f', 'framemd5', '-'], text=True)
    return [l.split(',')[-1].strip() for l in lines.splitlines() if l and not l.startswith('#')]
print('OUT', out, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest())
print('PROBE', json.dumps(probe(out)))
a, b = audio_md5(v4c), audio_md5(out)
print('AUDIO packets v4c', len(a), 'v5', len(b), 'identical', a == b)
# decoded frame count
n = sp.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
                     '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', str(out)], text=True).strip()
print('DECODED_FRAMES', n)
assert a == b and n == '1962'
print('RU4 MUX VERIFY PASS')
