"""U3-SPEC-MERGE-2 proof: spec_eval world matrices of the 4 census re-parented objects vs v6 evaluated matrices.
Reports max |translation| and max |3x3| error over each object's hide-render visible run (frames as in spec)."""
import json, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval
spec = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'unit3-build/spec')
transpose = '--no-transpose' in sys.argv
L = json.load(open(os.path.join(spec, 'layout.json'))); A = json.load(open(os.path.join(spec, 'anim.json')))
H = json.load(open(os.path.join(spec, 'u3-hide-render.json')))
if transpose:
    for n in ('History axis', 'Origin', 'Size axis', 'Shimmer bead | speedboat | rim'):
        L['objects'][n]['mpi'] = np.array(L['objects'][n]['mpi']).T.tolist()
d = os.path.join(ROOT, 'unit3-build/dump'); m = json.load(open(os.path.join(d, 'v6.json')))
keys = m['keys']; n = m['n_frames']; K = len(keys)
mw = np.fromfile(os.path.join(d, 'v6.mw.f32'), dtype=np.float32).reshape(n, K, 3, 4)
out = {}
for name in ('History axis', 'Origin', 'Size axis', 'Shimmer bead | speedboat | rim'):
    k = keys.index(name); et = er = 0.0; worst = None
    frames = [f for a, b in H['objects'][name]['runs'] for f in range(a, b + 1)]
    for f in frames:
        W = spec_eval.world_matrices(L, A, f, names=[name])[name]
        ref = mw[f - 1, k]
        t = float(np.abs(W[:3, 3] - ref[:, 3]).max()); r = float(np.abs(W[:3, :3] - ref[:, :3]).max())
        if t > et: et, worst = t, f
        er = max(er, r)
    out[name] = {'frames': [frames[0], frames[-1], len(frames)], 'max_translation_err': et, 'worst_frame': worst,
                 'max_basis_err': er}
print(json.dumps(out, indent=1))
