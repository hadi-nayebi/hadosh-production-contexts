# Flicker detector on tiles.npz: per tile, a frame-to-frame change that is a spike against its
# own neighbourhood (t-4..t+4 excluding t) and large in absolute terms, plus A-B-A reversals.
import sys, json, numpy as np
D = sys.argv[1]
z = np.load(D + '/tiles.npz'); d, aba, idx = z['d'], z['aba'], z['idx']
N = len(d)
spike = np.zeros(N); where = [None] * N
for t in range(N):
    nb = [d[u] for u in range(max(0, t - 4), min(N, t + 5)) if u != t]
    if not nb: continue
    med = np.median(np.stack(nb), axis=0)
    r = (d[t] - med)
    i = np.unravel_index(np.argmax(r), r.shape)
    spike[t] = r[i]; where[t] = [int(i[1]) * 16 * 2 + 16, int(i[0]) * 16 * 2 + 16]  # full-res centre
abam = aba.reshape(len(aba), -1).max(axis=1) if len(aba) else np.zeros(0)
abaw = [None] * len(aba)
for t in range(len(aba)):
    i = np.unravel_index(np.argmax(aba[t]), aba[t].shape); abaw[t] = [int(i[1]) * 32 + 16, int(i[0]) * 32 + 16]
out = {'spike': [[int(idx[t]), round(float(spike[t]), 2), where[t]] for t in np.argsort(-spike)[:25]],
       'aba': [[int(idx[t]), round(float(abam[t]), 2), abaw[t]] for t in np.argsort(-abam)[:25]],
       'spike_p99': round(float(np.percentile(spike, 99)), 2), 'aba_p99': round(float(np.percentile(abam, 99)), 2) if len(abam) else 0}
json.dump(out, open(D + '/flicker.json', 'w'), indent=0)
np.save(D + '/spike.npy', np.stack([idx, spike]))
print(json.dumps(out)[:3000])
