"""Cut 16: FLAC segments from the decoded film track (Cut 13/14 convention), production.json hashes."""
import subprocess as sp, json, hashlib, os
from pathlib import Path
P = Path.home()/'workspace/projects/section-zero-blender'
PROJ = P/'work/cut16'; film = P/'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'
spec = json.loads((PROJ/'production.json').read_text())
FR = sum(u['frames'] for u in spec['units']); assert FR == 15572
track = sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(film),'-vn','-af',f'atrim=end_sample={FR*1600}','-f','s24le','-'])
assert len(track) == FR*1600*6, len(track)
off = 0
for f, n in zip(spec['mix'], spec['mix_frames']):
    seg = track[off:off+n*1600*6]; off += n*1600*6
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','s24le','-ar','48000','-ac','2','-i','-','-c:a','flac',
            '-sample_fmt','s32','-bits_per_raw_sample','24',str(PROJ/f)], input=seg, check=True)
spec['pcm_sha256'] = hashlib.sha256(track).hexdigest()
spec['film_sha256'] = hashlib.sha256(film.read_bytes()).hexdigest()
pre = hashlib.sha256()
pr = sp.Popen(['ffmpeg','-nostdin','-v','error','-i',str(film),'-frames:v','1356','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
for chunk in iter(lambda: pr.stdout.read(1 << 20), b''): pre.update(chunk)
pr.wait(); spec['prefix_sha256'] = pre.hexdigest()
(PROJ/'production.json').write_text(json.dumps(spec, indent=2, ensure_ascii=False)+'\n')
print(json.dumps({k: spec[k] for k in ('pcm_sha256','film_sha256','prefix_sha256')}))
