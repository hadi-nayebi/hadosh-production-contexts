"""REV-U3-AUDIO independent probe (read-only on every input; writes only work/rev-u3-audio/).
Run: render-slot/cpulock --critical --job REV-U3-AUDIO -- nice -n 15 ~/workspace/tools/audioenv/bin/python3 work/rev-u3-audio/probe.py
"""
import os, sys, json, hashlib
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
W = P + 'work/rev-u3-audio/'
sys.path.insert(0, P + 'kit')
import qa as Q, audio as A
R, SPF = 48000, 1600
N1, N12, N3, NC1 = 1356, 4104, 4084, 842
n1, n12, n3, nc1 = N1 * SPF, N12 * SPF, N3 * SPF, NC1 * SPF
D = P + 'unit3-build/audio/'
out = {}


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def rd(p, a=0, b=None, dt='float64'):
    x = sf.read(p, start=a, stop=b, dtype=dt)[0]
    return x if x.ndim == 2 else x[:, None].repeat(2, 1)


def db(x):
    return float(20 * np.log10(np.sqrt(np.mean(np.asarray(x, 'float64') ** 2)) + 1e-12))


# ---------- 1. files: lengths, hashes, subtypes
files = dict(u3=D + 'u3-gen.wav', u3bed=D + 'u3-gen-music-bed.wav', full=D + 'units-01-03-joined.wav',
             c1j=D + 'units-01-03c1-joined.wav', slice=D + 'u3-c1-slice.wav',
             shipped=P + 'unit3-ravi-v2/work/audio/u3-v2.wav', clean=P + 'clean-music/units/u3-clean-bed.wav',
             pub=P + 'unit1-final/out/work/u12-mix.wav', fmix=P + 'cut16-build/work/film-mix.wav',
             fbed=P + 'cut16-build/work/film-bed.wav', fvoice=P + 'cut16-build/work/film-voice.wav',
             u2=P + 'unit2-ravi-v1/work/audio/u2-v1.wav', u2bed=P + 'unit2-ravi-v1/work/audio/u2-v1-music-bed.wav',
             u1=P + 'unit1-final/out/work/u1-kit-mix.wav', shut=P + 'clean-music/units/shutter-x0346.wav',
             rec=P + 'clean-music/src/workshop-score.f32.wav')
out['files'] = {k: dict(sha256=sha(v), frames_samples=sf.info(v).frames, sr=sf.info(v).samplerate,
                        ch=sf.info(v).channels, subtype=sf.info(v).subtype) for k, v in files.items()}
F = out['files']
exp = dict(u3=n3, u3bed=n3, full=n12 + n3, c1j=n12 + nc1, slice=nc1, pub=n12)
out['length_ok'] = {k: (F[k]['frames_samples'], v, F[k]['frames_samples'] == v) for k, v in exp.items()}
out['u3_sha_equals_shipped'] = F['u3']['sha256'] == F['shipped']['sha256']
out['bed_sha_equals_clean'] = F['u3bed']['sha256'] == F['clean']['sha256']

# ---------- 2. Unit 3 mix = bed + takes + shutter (independent re-synthesis)
u3 = rd(files['u3']); bed = rd(files['u3bed'])
spec = json.load(open(P + 'unit3-build/spec/sound.json'))['mix']
voice = np.zeros_like(u3)
for p, f in spec['takes']:
    t = rd(p); s0 = (int(f) - 1) * SPF
    m = min(len(t), n3 - s0); voice[s0:s0 + m] += t[:m]
sh = rd(files['shut']); so = int(spec['shutter'][0][1]); fx = np.zeros_like(u3); fx[so:so + len(sh)] += sh
res = u3 - (bed + voice + fx)
out['u3_resynth'] = dict(max_abs_residual=float(np.abs(res).max()), lsb24=float(np.abs(res).max() * 2 ** 23),
                         residual_without_shutter_at_shutter_db=db((u3 - bed - voice)[so:so + len(sh)]),
                         shutter_db=db(sh), note='residual ~1 LSB24 = PCM_24 quantisation of the sum')
# shutter not in bed: bed around shutter vs recording continuation (bed = rec[p+n]*env, no transient)
env = np.load(P + 'clean-music/units/u3-envelope.npy'); pp = 2040335
rec = rd(files['rec'], pp, pp + n3)
model = rec * env[:, None]
model[:R] = bed[:R]  # first second has the crossfade, checked separately
e = np.abs(bed - model)
out['bed_is_recording_x_env'] = dict(max_err_after_1s=float(e[R:].max()), lsb24=float(e[R:].max() * 2 ** 23),
                                     max_err_in_shutter_span=float(e[so:so + len(sh)].max()))
# ---------- 3. joined pieces
full = rd(files['full']); c1j = rd(files['c1j']); sl = rd(files['slice'])
fm = rd(files['fmix'], 0, n12); fb = rd(files['fbed'], 0, n12); fv = rd(files['fvoice'], 0, n12)
pub = rd(files['pub'])
out['full_u12_equals_cut16_mix'] = float(np.abs(full[:n12] - fm.astype(np.float32)).max())
out['full_u3_equals_u3gen'] = float(np.abs(full[n12:] - u3).max())
FS = 6467184
out['full_vs_published_before_fade'] = float(np.abs(full[:FS] - pub[:FS]).max())
out['full_vs_published_tail_max'] = float(np.abs(full[FS:n12] - pub[FS:]).max())
out['slice_equals_u3_first_842'] = float(np.abs(sl - u3[:nc1]).max())
out['c1j_equals_full_before_tail'] = float(np.abs(c1j[:len(c1j) - 99216] - full[:len(c1j) - 99216]).max())
# C1-joined tail: voice untouched (c1j - music_faded == voice); music reaches 0
tail0 = len(c1j) - 99216
vtail = np.concatenate([fv, u3 - bed])[tail0:n12 + nc1]
mus = c1j[tail0:] - vtail
out['c1j_tail'] = dict(start_s=tail0 / R, music_first_db=db(mus[:4800]), music_last_4800_db=db(mus[-4800:]),
                       music_last_abs=float(np.abs(mus[-1]).max()),
                       voice_in_tail_db=db(vtail), voice_last_2s_db=db(vtail[-2 * R:]))
# Did the locked Unit 2 standalone preview (u2-v1.wav) end with the music unfaded? compare to Cut 16 film mix
u2 = rd(files['u2'])
out['u2v1_len'] = len(u2)
out['cut16_u2_segment_vs_u2v1_max'] = float(np.abs(fm[n1:n12] - u2[:n12 - n1]).max()) if len(u2) == n12 - n1 else 'len mismatch'
u2b = rd(files['u2bed'])
out['u2v1_bed_last_0.5s_db'] = db(u2b[-R // 2:]); out['u2v1_bed_last_2s_db'] = db(u2b[-2 * R:])
out['u1_mix_vs_cut16_first'] = float(np.abs(rd(files['u1'])[:n1] - fm[:n1]).max()) if F['u1']['frames_samples'] >= n1 else 'short'
# ---------- 4. join 136.8 s: music continuity (gain each side vs recording), click, level per 0.5 s
JB = np.concatenate([fb, bed]); JM = full
recj = rd(files['rec'], n12 + R - 4 * R, n12 + R + 4 * R)   # recording aligned: film t <-> rec t + 1.0 s (Unit 2 run)
# Unit 2 run side: bed12 vs rec
def gain(x, y):
    x = x.mean(1); y = y.mean(1); return float(np.dot(x, y) / np.dot(y, y))
g = {}
for w in (2400, 9600):
    g['u2_side_%d' % w] = gain(fb[n12 - w:n12], recj[4 * R - w:4 * R])
    # Unit 3 side: the cos-weighted Unit 2 run inside u3 bed first second
    th = np.linspace(0, np.pi / 2, R, endpoint=False)
    u2part = bed[:R] - rd(files['rec'], pp, pp + R) * (env[:R] * np.sin(th))[:, None]
    g['u3_side_%d' % w] = gain(u2part[:w], recj[4 * R:4 * R + w])
out['join_gain_vs_recording'] = g
out['join_gain_step_db'] = 20 * np.log10(g['u3_side_2400'] / g['u2_side_2400'])
out['u3_xf_residual_vs_rec_cos_env_max'] = float(np.abs(u2part - recj[4 * R:5 * R] * (env[:R] * np.cos(th))[:, None]).max())
m = JM.mean(1); b = JB.mean(1)
d = np.abs(np.diff(m[n12 - 4800:n12 + 4800])); step = abs(m[n12] - m[n12 - 1])
out['join_click_mix'] = dict(step=float(step), p999=float(np.percentile(d, 99.9)), max_local=float(d.max()))
d = np.abs(np.diff(b[n12 - 4800:n12 + 4800])); step = abs(b[n12] - b[n12 - 1])
out['join_click_bed'] = dict(step=float(step), p999=float(np.percentile(d, 99.9)), max_local=float(d.max()))
out['bed_level_100ms'] = [(round(k * 0.1, 1), round(db(b[n12 + k * 4800:n12 + (k + 1) * 4800]), 1)) for k in range(-30, 30)]
# voice / music loudness split either side (3 s windows) to explain the +1.8 LU window step
JV = np.concatenate([fv, u3 - bed])
def lspan(x, tag):
    pth = W + '.tmp_%s.wav' % tag; sf.write(pth, x, R, subtype='FLOAT')
    r = A.loudness(pth); os.remove(pth); return r
out['window3s'] = {}
for tag, arr in (('mix', JM), ('voice', JV), ('music', JB)):
    out['window3s'][tag] = dict(before=lspan(arr[n12 - 3 * R:n12], tag + 'b'), after=lspan(arr[n12:n12 + 3 * R], tag + 'a'))
out['voice_activity_last3s_u2'] = [round(db(JV[n12 - 3 * R + k * R // 2:n12 - 3 * R + (k + 1) * R // 2]), 1) for k in range(6)]
out['voice_activity_first3s_u3'] = [round(db(JV[n12 + k * R // 2:n12 + (k + 1) * R // 2]), 1) for k in range(6)]
# whole-unit loudness
out['loud_u12_segment'] = lspan(JM[:n12], 'u12'); out['loud_u3'] = A.loudness(files['u3']); out['loud_full'] = A.loudness(files['full'])
out['loud_c1j'] = A.loudness(files['c1j'])
# ---------- 5. kit join_music: delivered, known-bad (published faded), locked 1->2 join, sliding fine-resolution
KBB = np.concatenate([rd(files['pub'])[:n12] - fv, bed])     # published music = published mix - voice (voice untouched there)
out['join_music_delivered'] = list(Q.join_music(JB, JV, R, n12 / R))
out['join_music_knownbad'] = list(Q.join_music(KBB, JV, R, n12 / R))
out['join_music_locked_1_2'] = list(Q.join_music(JB, JV, R, n1 / R))
def low_run(bb, j, thr=-55, win=4800, span=4):
    lv = [db(bb[j + k * win:j + (k + 1) * win]) for k in range(int(-span * R / win), int(span * R / win))]
    best = cur = 0; mn = min(lv)
    for v in lv:
        cur = cur + 1 if v < thr else 0; best = max(best, cur)
    return dict(longest_s=best * win / R, min_db=round(mn, 1))
out['fine_100ms'] = dict(delivered=low_run(JB, n12), knownbad=low_run(KBB, n12), locked_1_2=low_run(JB, n1))
out['knownbad_tail_level_100ms'] = [(round(k * 0.1, 1), round(db(KBB[n12 + k * 4800:n12 + (k + 1) * 4800]), 1)) for k in range(-25, 1)]
json.dump(out, open(W + 'probe.json', 'w'), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k not in ('files', 'bed_level_100ms', 'knownbad_tail_level_100ms')}, indent=1, default=str))
