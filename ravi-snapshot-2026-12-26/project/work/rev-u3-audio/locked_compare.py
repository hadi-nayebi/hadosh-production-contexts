"""Compare the AAC audio Hadi actually watched (locked Units-01-02 preview, Unit 2 preview) with the PCM the joined
build uses. AAC is lossy: report best lag, correlation and residual level per segment, never bit identity."""
import os, json
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); W = P + 'work/rev-u3-audio/'
R, SPF = 48000, 1600
n1, n12 = 1356 * SPF, 4104 * SPF
FS = 6467184
db = lambda x: float(20 * np.log10(np.sqrt(np.mean(np.asarray(x, 'float64') ** 2)) + 1e-12))
m = lambda a: a.mean(1) if a.ndim == 2 else a
L12 = m(sf.read(W + 'locked12.wav', dtype='float64')[0]); L2 = m(sf.read(W + 'locked2.wav', dtype='float64')[0])
pub = m(sf.read(P + 'unit1-final/out/work/u12-mix.wav', dtype='float64')[0])
full = m(sf.read(P + 'unit3-build/audio/units-01-03-joined.wav', dtype='float64', stop=n12)[0])
u2 = m(sf.read(P + 'unit2-ravi-v1/work/audio/u2-v1.wav', dtype='float64')[0])


def best(a, b, lo=-3000, hi=3000, seg=(R * 10, R * 20)):
    s0, s1 = seg; x = a[s0:s1]; y = b[s0 + lo:s1 + hi]
    nf = 1 << int(np.ceil(np.log2(len(x) + len(y))))
    cc = np.fft.irfft(np.fft.rfft(y, nf) * np.conj(np.fft.rfft(x, nf)), nf)[:len(y) - len(x) + 1]
    k = int(np.argmax(cc)); lag = lo + k
    yy = b[s0 + lag:s1 + lag]
    return (lag, float(np.dot(x, yy) / np.sqrt(np.dot(x, x) * np.dot(yy, yy))))


out = {'locked12_len': len(L12), 'locked2_len': len(L2)}
lag, c = best(pub, L12)          # L12[i+lag] ~ pub[i]
out['locked12_vs_pub_lag'] = lag; out['locked12_vs_pub_corr_10_20s'] = c
def seg_stats(ref, aac, lag, a, b):
    x = ref[a:b]; y = aac[a + lag:b + lag]; n = min(len(x), len(y)); x, y = x[:n], y[:n]
    g = float(np.dot(x, y) / np.dot(x, x)); r = y - g * x
    return dict(corr=float(np.dot(x, y) / np.sqrt(np.dot(x, x) * np.dot(y, y))), gain=g, ref_db=db(x), resid_db=db(r))
out['locked12_vs_pub'] = {k: seg_stats(pub, L12, lag, a, b) for k, (a, b) in dict(
    u1=(R, n1 - R), u2_body=(n1 + R, FS - R), tail_faded_published=(FS, n12 - 2000)).items()}
out['locked12_vs_full_tail_unfaded'] = seg_stats(full, L12, lag, FS, n12 - 2000)
# Unit 2 alone preview (u2-v1) — what music did Hadi hear at the END of Unit 2 when watching Unit 2 alone?
lag2, c2 = best(u2, L2)
out['locked2_vs_u2v1_lag'] = lag2; out['locked2_vs_u2v1_corr'] = c2
out['locked2_tail_vs_u2v1'] = seg_stats(u2, L2, lag2, len(u2) - (n12 - FS), len(u2) - 2000)
out['u2v1_tail_vs_full_tail'] = dict(max_abs=float(np.abs(u2[-(n12 - FS):] - full[FS:n12]).max()))
out['locked2_last_2s_db'] = db(L2[-2 * R:]); out['locked12_last_2s_db'] = db(L12[-2 * R:])
json.dump(out, open(W + 'locked_compare.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
