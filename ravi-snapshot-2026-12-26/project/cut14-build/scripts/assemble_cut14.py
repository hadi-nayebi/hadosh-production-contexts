"""Assemble the Cut 14 film (Units 1-6) from verified parts. Offline; writes only under cut14-build/ and work/cut14/Audio.
Picture: Unit 1 FINAL frames 1-1123 + re-rendered 1124-1356 (sign stays) + Cut 13 film for everything else,
except Unit 4 local frames 50-1887 (re-rendered with the sign on the back bench).
Audio: Unit 1 FINAL mix + Cut 13 Mix-02..13, encoded once to AAC; the FLAC segments are then cut from the
decoded film track (same convention as Cut 13, where the FLACs equal the decoded film audio)."""
import subprocess as sp, json, hashlib, os, sys, time
from pathlib import Path
P = Path.home()/'workspace/projects/section-zero-blender'
W = P/'work'; C = P/'cut14-build'; PROJ = W/'cut14'
F13 = W/'film13.mp4'; FIN = P/'unit1-final/Unit-01-Ravi-FINAL.mp4'
U4 = C/'u4cache/u4/u4_50_1887.mp4'; U2 = C/'u2cache/u2/u2_1_10.mp4'; PNG = C/'u1/frames'
OUT = C/'out'; OUT.mkdir(exist_ok=True)
spec = json.loads((PROJ/'production.json').read_text())
FR = sum(u['frames'] for u in spec['units']); assert FR == 15606
t0 = time.time()
def run(cmd): sp.run(cmd, check=True)
# 1. full PCM mix: new Mix-01 + Cut 13 Mix-02..13
pcm = OUT/'mix.s24le'
with pcm.open('wb') as o:
    for i, f in enumerate(spec['mix']):  # sources: Unit 1 FINAL mix + untouched Cut 13 segments
        src = P/'unit1-final/work/u1-final-mix.wav' if i == 0 else W/'cut13'/f
        o.write(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(src),'-f','s24le','-']))
assert pcm.stat().st_size == FR*1600*6
# 2. picture + audio in one encode
film = OUT/'Direction-Units-01-06-Cut-14.mp4'
if film.exists(): film.unlink()
g = ('[0:v]trim=start_frame=0:end_frame=1123,setpts=PTS-STARTPTS[a];'
     '[1:v]format=yuv420p,setpts=PTS-STARTPTS[b];'
     '[5:v]setpts=PTS-STARTPTS[u2];'
     '[2:v]trim=start_frame=1300:end_frame=8266,setpts=PTS-STARTPTS[c];'
     '[3:v]setpts=PTS-STARTPTS[d];'
     '[2:v]trim=start_frame=10104:end_frame=15540,setpts=PTS-STARTPTS[e];'
     '[a][b][u2][c][d][e]concat=n=6:v=1:a=0,settb=1/30,setpts=N[v]')
run(['ffmpeg','-nostdin','-v','error','-i',str(FIN),'-framerate','30','-start_number','1124','-i',str(PNG/'%04d.png'),
     '-i',str(F13),'-i',str(U4),'-f','s24le','-ar','48000','-ac','2','-i',str(pcm),'-i',str(U2),
     '-filter_complex',g,'-map','[v]','-map','4:a','-r','30','-c:v','libx264','-crf','14','-preset','veryfast',
     '-threads','1','-pix_fmt','yuv420p','-g','120','-c:a','aac','-b:a','256k','-movie_timescale','48000',
     '-movflags','+faststart',str(film)])
# 3. FLAC segments from the decoded film track
track = sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(film),'-vn','-af',f'atrim=end_sample={FR*1600}','-f','s24le','-'])
assert len(track) == FR*1600*6, len(track)
off = 0
for f, n in zip(spec['mix'], spec['mix_frames']):
    seg = track[off:off+n*1600*6]; off += n*1600*6
    p = sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','s24le','-ar','48000','-ac','2','-i','-','-c:a','flac',
                '-sample_fmt','s32','-bits_per_raw_sample','24',str(PROJ/f)], input=seg, check=True)
pcm_sha = hashlib.sha256(track).hexdigest()
film_sha = hashlib.sha256(film.read_bytes()).hexdigest()
spec['pcm_sha256'] = pcm_sha; spec['film_sha256'] = film_sha
# prefix = first unit's decoded picture? keep Cut 13 meaning: sha of Unit 1 decoded frames (rgb24)
pre = hashlib.sha256()
pr = sp.Popen(['ffmpeg','-nostdin','-v','error','-i',str(film),'-frames:v','1356','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
for chunk in iter(lambda: pr.stdout.read(1 << 20), b''): pre.update(chunk)
pr.wait(); spec['prefix_sha256'] = pre.hexdigest()
(PROJ/'production.json').write_text(json.dumps(spec, indent=2, ensure_ascii=False)+'\n')
# 4. per-unit movies for changed units (1 and 4)
starts = [1]
for u in spec['units']: starts.append(starts[-1]+u['frames'])
for i, name in [(0,'Direction-01-FINAL.mp4'), (1,'Direction-02-Cut-14.mp4'), (3,'Direction-04-Cut-14.mp4')]:
    a, b = starts[i], starts[i+1]-1; o = OUT/name
    if o.exists(): o.unlink()
    run(['ffmpeg','-nostdin','-v','error','-i',str(film),'-vf',f'trim=start_frame={a-1}:end_frame={b},setpts=PTS-STARTPTS',
         '-af',f'atrim=start_sample={(a-1)*1600}:end_sample={b*1600},asetpts=PTS-STARTPTS','-c:v','libx264','-crf','14',
         '-preset','veryfast','-threads','1','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movie_timescale','48000',
         '-movflags','+faststart',str(o)])
os.unlink(pcm)
print(json.dumps(dict(film=str(film), film_sha256=film_sha, pcm_sha256=pcm_sha, prefix=spec['prefix_sha256'], seconds=round(time.time()-t0,1))))
