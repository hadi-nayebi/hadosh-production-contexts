"""QA for the Unit 3 v2 contrast fix. Output frames (1-based). Compares new picture with v1 (accent mask) and with the
previous v2 (everything outside the three ranges must be unchanged up to codec noise)."""
import subprocess, numpy as np, json, sys
P = '/home/hatch/workspace/projects/section-zero-blender/'
V1 = P + 'unit3-ravi-v1/deliver/Unit-03-Ravi-v1.mp4'
OLD = P + 'unit3-ravi-v2/contrast-fix/out/Unit-03-Ravi-v2-pre-contrast.mp4'
NEW = sys.argv[1]
W, H = 1280, 720
def grab(path, a, n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{(a-1)/30+0.001:.4f}', '-i', path, '-frames:v', str(n),
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
def lin(c): c = c/255.0; return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def Y(x): l = lin(np.asarray(x, np.float32)); return l[..., 0]*0.2126+l[..., 1]*0.7152+l[..., 2]*0.0722
cr = lambda p, q: (max(p, q)+0.05)/(min(p, q)+0.05)
RANGES = dict(glow=(1500, 1530, 1508), arrowheads=(2890, 2930, 2893), shimmer=(3920, 3945, 3932))
out = {}
for name, (a, b, word) in RANGES.items():
    n = b - a + 1; A = grab(V1, a, n); B = grab(NEW, a, n); rows = []
    for i in range(n):
        d = np.abs(B[i].astype(np.int16)-A[i].astype(np.int16)).max(-1); m = d > 20
        if m.sum() < 20: rows.append(dict(f=a+i, px=int(m.sum()))); continue
        ys, xs = np.nonzero(m); pad = 6
        sl = (slice(max(0, ys.min()-pad), ys.max()+pad+1), slice(max(0, xs.min()-pad), xs.max()+pad+1))
        dd = np.abs(B[i][sl].astype(np.int16)-A[i][sl].astype(np.int16)).max(-1)
        bgc = B[i][sl][dd <= 8]; bgc = bgc[Y(bgc) > 0.6]   # cream paper around it
        acc = B[i][m]; La = float(np.median(Y(acc))); Lb = float(np.median(Y(bgc)))
        La90 = float(np.percentile(Y(acc), 90))
        rows.append(dict(f=a+i, px=int(m.sum()), diff=float(d[m].mean()), col=np.median(acc, 0).astype(int).tolist(),
                         cream=np.median(bgc, 0).astype(int).tolist(), ratio=round(cr(La, Lb), 2), ratio_bright10=round(cr(La90, Lb), 2)))
    act = [r for r in rows if 'ratio' in r]
    peak = max(act, key=lambda r: r['px']*r['diff'])
    out[name] = dict(word_frame=word, active=[act[0]['f'], act[-1]['f']], peak_frame=peak['f'], peak=peak,
                     min_ratio=min(r['ratio'] for r in act), min_ratio_bright10=min(r['ratio_bright10'] for r in act), rows=rows)
    print(name, 'active', out[name]['active'], 'peak', peak['f'], 'word', word, 'peak ratio', peak['ratio'], 'min', out[name]['min_ratio'],
          'min bright10', out[name]['min_ratio_bright10'])
# unchanged elsewhere vs previous v2
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', OLD, '-i', NEW, '-lavfi', '[0:v][1:v]blend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YMAX:file=-', '-f', 'null', '-'],
                   capture_output=True, text=True)
ym = [float(l.split('=')[1]) for l in p.stdout.splitlines() if 'YMAX' in l]
chg = [i+1 for i, v in enumerate(ym) if v > 24]
out['vs_previous_v2'] = dict(frames=len(ym), frames_over_24=chg, max_outside=max([v for i, v in enumerate(ym) if not any(lo <= i+1 <= hi for lo, hi, _ in RANGES.values())] or [0]))
print('frames', len(ym), 'changed>24:', chg[:5], '...', chg[-5:], len(chg), 'max YMAX outside ranges', out['vs_previous_v2']['max_outside'])
json.dump(out, open(P + 'unit3-ravi-v2/contrast-fix/qa_contrast.json', 'w'), indent=1)
