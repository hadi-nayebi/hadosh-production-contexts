"""Stitch check: Unit 2 FINAL (Cut 16) -> Unit 3 · Ravi v1 -> Unit 4 (Cut 16), picture + sound, and music level across both joins.
Sound follows Cut 16's join method: every unit's music = one untouched run of its own score; each score starts where the
previous one ends (Unit 3 score enters at Unit 2's natural score end, 62 frames before the U2->3 picture join; Unit 4's score
enters where Unit 3's ends, now 1 frame before the U3->4 picture join because Unit 3 v1 is 61 frames shorter).
Outputs work/stitch/U2-U3v1-U4.mp4 and logs/stitch.json."""
import sys, os, json, subprocess as sp
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); W = P + 'unit3-ravi-v1/'
sys.path.insert(0, P + 'kit'); import qa as KQ, encode as ENC, audio as KA
R = 48000; SPF = 1600
FILM = P + 'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'
U2 = (1357, 4104); U4 = (8250, 10157)               # Cut 16 film frames (1-based, inclusive)
n2 = U2[1] - U2[0] + 1; n3 = 4084; n4 = U4[1] - U4[0] + 1; N = n2 + n3 + n4
def rd(p):
    a, r = sf.read(p, dtype='float64'); assert r == R; return a if a.ndim == 2 else a[:, None].repeat(2, 1)
def sl(path, f0, n):   # read only the needed slice (the whole-film float wavs are ~400 MB each)
    a, r = sf.read(path, start=(f0 - 1) * SPF, stop=(f0 - 1 + n) * SPF, dtype='float64'); return a if a.ndim == 2 else a[:, None].repeat(2, 1)
fbed = P + 'cut16-build/work/film-bed.wav'; fvoi = P + 'cut16-build/work/film-voice.wav'
u3mix = rd(W + 'work/audio/u3-v1.wav'); u3bed = rd(W + 'work/audio/u3-v1-music-bed.wav'); u3voi = u3mix - u3bed
g4 = json.load(open(P + 'cut16-build/logs/music_gain.json'))['4']['g_med']
s4 = rd(P + 'unit1-final/work/snd/04/u4-score.wav') * g4
bed = np.zeros((N * SPF, 2)); voi = np.zeros_like(bed)
# Unit 2 part: Cut 16 bed (Unit 2 score tail + the first 62 frames of Unit 3's score) and voice, unchanged
bed[:n2 * SPF] = sl(fbed, U2[0], n2); voi[:n2 * SPF] = sl(fvoi, U2[0], n2)
# Unit 3 v1
bed[n2 * SPF:(n2 + n3) * SPF] = u3bed; voi[n2 * SPF:(n2 + n3) * SPF] = u3voi
# Unit 4: voice unchanged; its score starts where Unit 3's ends (u3 bed used samples from offset 62 frames)
u3log = json.load(open(W + 'work/audio/u3-v1.json'))
a4 = n2 * SPF + u3log['used']                         # sample where Unit 3's score ran out
voi[(n2 + n3) * SPF:] = sl(fvoi, U4[0], n4)
k = min(len(s4), len(bed) - a4); bed[a4:a4 + k] += s4[:k]
mix = bed + voi
os.makedirs(W + 'work/stitch', exist_ok=True)
sf.write(W + 'work/stitch/stitch-mix.wav', mix, R, subtype='FLOAT')
j1, j2 = n2 / 30, (n2 + n3) / 30
rows = [KQ.join_music(bed, voi, R, j1), KQ.join_music(bed, voi, R, j2)]
# continuity proof at the joins: the bed is the scores' own samples back to back (no gap, no overlap)
s3 = rd(P + 'unit1-final/work/snd/03/u3-score.wav')
c1 = float(np.abs(bed[n2 * SPF - 62 * SPF:n2 * SPF + 62 * SPF] - s3[:124 * SPF]).max())     # U3 score continuous across the U2->3 join
c2 = float(np.abs(bed[a4 - 48000:a4] - s3[-48000:]).max()); c3 = float(np.abs(bed[a4:a4 + 48000] - s4[:48000]).max())
lv = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-12)
levels = {lab: round(lv(bed[int(t * R):int((t + .5) * R)]), 1) for lab, t in
          [('U2->3 -1.0 s', j1 - 1), ('U2->3 +0.5 s', j1 + .5), ('U3->4 -1.0 s', j2 - 1), ('U3->4 +0.5 s', j2 + .5)]}
# picture: Unit 2 FINAL (Cut 16 video) + Unit 3 v1 + Unit 4 from the film, in yuv420p
FS = 1280 * 720 * 3 // 2
out = W + 'work/stitch/U2FINAL-U3v1-U4.mp4'
enc = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1280x720', '-r', '30', '-i', '-',
       '-i', W + 'work/stitch/stitch-mix.wav', '-map', '0:v', '-map', '1:a', *ENC.VIDEO, '-threads', '2', *ENC.AUDIO, *ENC.MUX, out]
pe = sp.Popen(enc, stdin=sp.PIPE)
for f, ss, n in [(P + 'cut16-build/out/Unit-02-FINAL-video.mp4', None, n2), (W + 'Unit-03-Ravi-v1.mp4', None, n3), (FILM, U4[0], n4)]:
    cmd = ['ffmpeg', '-v', 'error', '-threads', '2'] + (['-ss', '%.5f' % ((ss - 1 - 2) / 30)] if ss else []) + ['-i', f]
    cmd += (['-vf', 'select=between(n\\,2\\,%d)' % (n + 1), '-fps_mode', 'passthrough'] if ss else ['-frames:v', str(n)]) + ['-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-']
    dp = sp.Popen(cmd, stdout=sp.PIPE); got = 0      # stream frame by frame (whole units do not fit in memory)
    while True:
        b = dp.stdout.read(FS)
        if not b: break
        assert len(b) == FS; pe.stdin.write(b); got += 1
    assert dp.wait() == 0 and got == n, (f, got, n)
pe.stdin.close(); assert pe.wait() == 0
res = dict(frames=N, joins_s=[j1, j2], music_join=rows, score_continuity_max_err=dict(u3_across_u2_join=c1, u3_tail=c2, u4_head=c3),
           levels_db=levels, u4_score_enters_frames_before_join=round((n2 + n3) - a4 / SPF, 3), loudness=KA.loudness(out), out=out)
json.dump(res, open(W + 'logs/stitch.json', 'w'), indent=1, default=str); print(json.dumps(res, indent=1, default=str))
