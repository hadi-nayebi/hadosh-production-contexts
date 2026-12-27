"""DAILY-U3-C5 joined audio: Units 1-2 + Unit 3 frames 1-3461 (7565 frames), same method as
build_joined_audio_u3.py C1 joined: unfaded film mix for Units 1-2, u3-gen.wav appended
sample-exact, raised-cosine fade on the MUSIC stem only over the last 99,216 samples
(preview ends inside Unit 3's music), voice untouched."""
import os, sys, json, hashlib
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit'); sys.path.insert(0, P + 'unit1-build/render')
import assemble_u1 as U1

R, SPF, N12, NU3 = 48000, 1600, 4104, 3461
TAIL = 99216
D = P + 'unit3-build/audio/'
OUT = D + 'units-01-03c1c2c3c4c5-joined.wav'

def st(a):
    return a if a.ndim == 2 else a[:, None].repeat(2, 1)
def rd(p, a=0, b=None):
    return st(sf.read(p, start=a, stop=b, dtype='float64')[0])
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

n12, nu3 = N12 * SPF, NU3 * SPF
fm, fb, fv = rd(U1.FILM_MIX, 0, n12), rd(U1.FILM_BED, 0, n12), rd(U1.FILM_VOICE, 0, n12)
u3, u3b = rd(D + 'u3-gen.wav', 0, nu3), rd(D + 'u3-gen-music-bed.wav', 0, nu3)
u3v = u3 - u3b
cb = np.concatenate([fb, u3b]); cv = np.concatenate([fv, u3v]); cm = np.concatenate([fm, u3])
i0 = len(cm) - TAIL
out, music = U1.stem_tail_fade(cb.astype(np.float32), cv.astype(np.float32), cm.astype(np.float32), i0)
vres = U1.check_stems(cb.astype(np.float32), cv.astype(np.float32), cm.astype(np.float32), out, music, i0)
sf.write(OUT, out, R, subtype='FLOAT')
rb = sf.read(OUT, dtype='float64')[0]
full = rd(D + 'units-01-03-joined.wav', 0, n12 + nu3)
proof = dict(out=OUT, sha256=sha(OUT), samples=len(rb), frames=len(rb) / SPF,
             expected_samples=(N12 + NU3) * SPF,
             identical_to_full_joined_before_fade=bool(np.array_equal(rb[:i0], full[:i0])),
             voice_residual_max=float(vres), music_last_sample=float(music[-1].max()),
             fade_start_sample=i0, fade_len_s=TAIL / R)
proof['verdict'] = 'PASS' if (len(rb) == proof['expected_samples']
                              and proof['identical_to_full_joined_before_fade']) else 'FAIL'
json.dump(proof, open(P + 'work/daily-u3-c5/joined-audio-proof.json', 'w'), indent=1)
print(json.dumps(proof, indent=1))
sys.exit(0 if proof['verdict'] == 'PASS' else 1)
