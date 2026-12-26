"""REV-DRAFT-PRESET-2 probe: own cases beyond H1/H2. Plain Python, no Blender, temp dirs only."""
import os, sys, tempfile, json, struct, zlib, shutil
P = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(P, 'draft'))
import draft_core as D
W, H = D.draft_size()

def png(w, h, rgb):
    raw = b''.join(b'\x00' + bytes(tuple(rgb) + (255,)) * w for _ in range(h))
    def ch(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 1)) + ch(b'IEND', b'')

res = {}
tmp = tempfile.mkdtemp()
chunk = {'id': 'c01', 'start': 1, 'end': 12}
fo = os.path.join(tmp, 'u9', 'c01'); os.makedirs(fo)
shot = os.path.join(tmp, 'shot.blend'); open(shot, 'wb').write(b'SHOT-v1 links //lib.blend')
lib = os.path.join(tmp, 'lib.blend'); open(lib, 'wb').write(b'LIB-v1 sign colour A')
def draw(rgb):
    for f in D.chunk_frames(chunk):
        p = os.path.join(fo, D.PATTERN % f)
        if not os.path.exists(p): open(p, 'wb').write(png(W, H, rgb))
D.prep_chunk(fo, 'u9', chunk, shot); draw((200, 0, 0))

# P1 linked library fixed, shot blend untouched -> re-draw must re-draw
open(lib, 'wb').write(b'LIB-v2 sign colour B (the fix)')
r = D.prep_chunk(fo, 'u9', chunk, shot)
res['P1 library edit, shot unchanged: frames moved'] = r['moved']
res['P1 check problems after redraw'] = (D.frame_problems(fo, chunk), D.manifest_problems(fo, 'u9', chunk, D.sha256_file(shot)))
res['P1 HOLE'] = r['moved'] == []

# P2 kit preset/draft script change: manifest records none of it
res['P2 manifest keys'] = sorted(D.MANIFEST_KEYS)
res['P2 HOLE (no render_preset / draft_preset / library hash in manifest)'] = not any(k for k in D.MANIFEST_KEYS if 'preset' in k or 'lib' in k)

# P3 blend edited between prep and render -> check must fail
open(shot, 'wb').write(b'SHOT-v2 edited mid-render')
res['P3 check after mid-render edit'] = D.manifest_problems(fo, 'u9', chunk, D.sha256_file(shot))
r = D.prep_chunk(fo, 'u9', chunk, shot)
res['P3 next prep supersedes all'] = r['moved']
draw((0, 200, 0))

# P4 range change resume: c01 1-12 -> 1-8, frames 9,11 outside must leave too
c2 = {'id': 'c01', 'start': 1, 'end': 8}
r = D.prep_chunk(fo, 'u9', c2, shot)
res['P4 range change moved (in-range report)'] = r['moved']
res['P4 left in folder'] = sorted(x for x in os.listdir(fo) if x.endswith('.png'))

# P5 forged manifest: frames from another blend + manifest copied with right SHA
other = os.path.join(tmp, 'other'); os.makedirs(other)
for f in D.chunk_frames(c2): open(os.path.join(other, D.PATTERN % f), 'wb').write(png(W, H, (9, 9, 9)))
shutil.copy(os.path.join(fo, 'manifest.json'), other)
res['P5 forged manifest accepted (flag: needs deliberate copy)'] = D.manifest_problems(other, 'u9', c2, D.sha256_file(shot)) == []

# P6 equal-length audio from another film/unit accepted (length-only binding)
import subprocess
a = os.path.join(tmp, 'a.wav'); b = os.path.join(tmp, 'b.wav')
for p, fr in ((a, 440), (b, 880)):
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=f=%d:sample_rate=48000:d=0.4' % fr, '-c:a', 'pcm_s16le', p])
res['P6 other film wav, equal length accepted (flag)'] = D.audio_problems(b, 12) == []
for k, v in res.items(): print(k, ':', v)
shutil.rmtree(tmp)
