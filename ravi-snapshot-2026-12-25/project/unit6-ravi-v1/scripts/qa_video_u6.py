"""Unit 6 v1 video QA: frame map vs Cut 16, unexpected diffs, black frames, duplicates, joins, item-on-word luma peaks."""
import subprocess as sp, numpy as np, json, os
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); W = P + 'unit6-ravi-v1/'
FILM = P + 'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; OFF = 13232
def dec(path, ss=None, n=None, sz='160:90'):
    a = ['ffmpeg', '-nostdin', '-v', 'error'] + (['-ss', ss] if ss else []) + ['-i', path] + (['-frames:v', str(n)] if n else []) + ['-vf', 'scale=' + sz, '-f', 'rawvideo', '-pix_fmt', 'gray', '-']
    w, h = map(int, sz.split(':'))
    return np.frombuffer(sp.run(a, capture_output=True).stdout, 'u1').reshape(-1, h, w).astype(np.int16)
v = dec(W + 'deliver/Unit-06-Ravi-v1.mp4')
c = dec(FILM, ss='%.4f' % (OFF / 30), n=2340)
src = []
for f in range(1, 2341):
    if 1614 <= f <= 1624: continue
    src.append(f)
    if f == 365: src += [365] * 17
N = len(src); assert N == len(v) == 2346, (N, len(v), len(c))
segs = json.load(open(W + 'logs/segments.json'))
changed = [(a, b) for _, a, b in segs]
inch = lambda f: any(a <= f <= b for a, b in changed)
d = np.array([np.abs(v[i] - c[src[i] - 1]).max() for i in range(N)])
md = np.array([np.abs(v[i] - c[src[i] - 1]).mean() for i in range(N)])
m = np.array([x.mean() for x in v])
unch = [i for i in range(N) if not inch(src[i])]
big = [(i + 1, src[i], int(d[i])) for i in unch if d[i] > 40]
dup = [i + 1 for i in range(1, N) if np.abs(v[i] - v[i - 1]).max() == 0]
out = dict(frames=N, duration_s=round(N / 30, 3), black_frames=int((m < 8).sum()), min_mean_luma=round(float(m.min()), 2),
           mean_luma_v1=round(float(m.mean()), 2), mean_luma_cut16=round(float(c.mean()), 2),
           unchanged_frames=len(unch), max_absdiff_unchanged_160px=int(d[unch].max()), mean_absdiff_unchanged=round(float(md[unch].mean()), 3),
           n_unexpected_big_diffs=len(big), unexpected=big[:30],
           changed_ranges_maxdiff={f'{a}-{b}': int(max(d[i] for i in range(N) if a <= src[i] <= b)) for a, b in changed},
           exact_duplicate_frames=len(dup), duplicate_frames_out=dup[:40],
           last_frame_maxdiff_vs_cut16_last=int(d[-1]))
# 5->6 join: Unit 5 v1 last frame vs Unit 6 v1 first frame, compared with Cut 16's own 5->6 step
u5last = np.frombuffer(sp.run(['ffmpeg','-nostdin','-v','error','-sseof','-0.5','-i',P+'unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout,'u1').reshape(-1,720,1280)[-1].astype(np.int16)
v1first = dec(W + 'deliver/Unit-06-Ravi-v1.mp4', n=1, sz='1280:720')[0]
c16 = dec(FILM, ss='%.4f' % ((OFF - 1) / 30), n=2, sz='1280:720')
out['join_5_6'] = dict(u5v1_last_vs_u6v1_first_mean=round(float(np.abs(u5last - v1first).mean()), 3),
                       u5v1_last_vs_u6v1_first_max=int(np.abs(u5last - v1first).max()),
                       cut16_same_join_mean=round(float(np.abs(c16[0] - c16[1]).mean()), 3),
                       u6v1_first_vs_cut16_F1_mean=round(float(np.abs(v1first - c16[1]).mean()), 3))
out['film_end'] = dict(last_frame_mean_luma=round(float(m[-1]), 2), cut16_last_mean_luma=round(float(c[-1].mean()), 2), last_10_frames_max_step=int(max(np.abs(v[i] - v[i - 1]).max() for i in range(N - 10, N))))
json.dump(out, open(W + 'deliver/QA-video.json', 'w'), indent=1); print(json.dumps(out, indent=1))
