"""DAILY-U3-C6 joined audio proof: unit3-build/audio/units-01-03-joined.wav must be
Units 1-2 film mix (4104 frames) + u3-gen.wav (4084 frames) sample-exact, 8188 frames.
Any tail difference is measured and named, never assumed."""
import os, sys, json, hashlib
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit'); sys.path.insert(0, P + 'unit1-build/render')
import assemble_u1 as U1

R, SPF, N12, NU3 = 48000, 1600, 4104, 4084
D = P + 'unit3-build/audio/'
JOINED = D + 'units-01-03-joined.wav'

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

joined = rd(JOINED)
expect = np.concatenate([rd(U1.FILM_MIX, 0, N12 * SPF), rd(D + 'u3-gen.wav', 0, NU3 * SPF)])
assert len(expect) == (N12 + NU3) * SPF, len(expect)
diff = np.abs(joined[:len(expect)] - expect).max(axis=1) if len(joined) >= len(expect) else None
nz = np.nonzero(diff > 0)[0] if diff is not None else []
proof = dict(joined=JOINED, sha256=sha(JOINED), samples=len(joined),
             frames=len(joined) / SPF, expected_samples=(N12 + NU3) * SPF,
             u3_gen_sha256=sha(D + 'u3-gen.wav'),
             diff_samples=int(len(nz)),
             first_diff_sample=int(nz[0]) if len(nz) else None,
             max_diff=float(diff.max()) if diff is not None else None)
proof['verdict'] = 'PASS' if (len(joined) == proof['expected_samples']
                              and proof['diff_samples'] == 0) else 'FAIL'
json.dump(proof, open(P + 'work/daily-u3-c6/joined-audio-proof.json', 'w'), indent=1)
print(json.dumps(proof, indent=1))
sys.exit(0 if proof['verdict'] == 'PASS' else 1)
