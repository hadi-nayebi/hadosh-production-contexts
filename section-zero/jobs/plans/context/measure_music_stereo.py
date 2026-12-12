#!/usr/bin/env python3
"""row 6486 STEREO copy of work/5330/measure.py (was mono proxy). row 6038 join loudness: score bus (music only, no voice) rendered with the SHIPPED music_segments + music_envelope
of tools/audio_mix_reference_ffmpeg.py (extracted by ast from the tree under test), x gain x gainKeys (duck optional).
Short-term loudness = BS.1770 K-weighted mean square over 400 ms windows [at-0.4, at) and [at, at+0.4).
Usage: python3 measure.py TREE [--duck] [--times t1,t2,...]   (default: every edit join)"""
import ast, json, sys, numpy as np, pathlib
from scipy.signal import lfilter
T = pathlib.Path(sys.argv[1]).resolve(); duck = '--duck' in sys.argv
tool = T / 'tools' / 'audio_mix_reference_ffmpeg.py'; src = tool.read_text(); ns = {'np': np}
for n in ast.parse(src).body:
    if isinstance(n, ast.FunctionDef) and n.name in ('music_segments', 'curve_at', 'duck_spans', 'music_envelope'):
        exec(ast.get_source_segment(src, n), ns)
import subprocess, hashlib
# row 6486 (L: stereo, never a mono proxy): decode the shipped asset STEREO (-ac 2) like music_bus; power summed over channels (BS.1770 G=1,1)
sr = 48000; _mp3 = T / 'system/scenes/assets/audio/score/workshop-score.mp3'
print('asset', _mp3, hashlib.sha256(_mp3.read_bytes()).hexdigest()[:8])
x = np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(_mp3),'-ac','2','-ar',str(sr),'-f','f32le','-']), dtype=np.float32).astype(np.float64).reshape(-1, 2)
sys.path.insert(0, str(T / 'system' / 'capture')); import scene_include
spec = scene_include.load(T / 'system/scenes/section-zero-b001-035.final.json'); m = spec['music']
import os
if os.environ.get('GK'): m['gainKeys']=json.loads(os.environ['GK'])
dur = float(spec['duration'])
voice = [c for c in spec['audio'] if str(c.get('id', '')).startswith('voice-')]
if duck:
    te, E = ns['music_envelope'](m, voice, dur)
else:
    mm = dict(m); mm.pop('duck', None); te, E = ns['music_envelope'](mm, [], dur)
SEG = ns['music_segments'](m, dur)
# K-weighting (BS.1770-4, 48 kHz)
b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
def render(t0, t1):
    n = int(round((t1 - t0) * sr)); out = np.zeros((n, 2)); tt = t0 + np.arange(n) / sr
    for s0, s1, f0, fin, fout in SEG:
        lo, hi = max(t0, s0), min(t1, s1)
        if hi <= lo: continue
        i0, i1 = int(round((lo - t0) * sr)), int(round((hi - t0) * sr)); t = tt[i0:i1]
        idx = np.round((f0 + (t - s0)) * sr).astype(int); seg = np.where(((idx >= 0) & (idx < len(x)))[:, None], x[np.clip(idx, 0, len(x) - 1)], 0)
        g = np.ones_like(t)
        if fin: g *= np.where(t < fin[0], 0, np.sin(np.pi / 2 * np.clip((t - fin[0]) / (fin[1] - fin[0]), 0, 1)))
        if fout: g *= np.where(t > fout[1], 0, np.cos(np.pi / 2 * np.clip((t - fout[0]) / (fout[1] - fout[0]), 0, 1)))
        out[i0:i1] += seg * g[:, None]
    return out * np.interp(tt, te, E)[:, None]
def ms(v): return np.mean(np.sum(v ** 2, axis=1)) if v.ndim == 2 else np.mean(v ** 2)
def lufs(v): return -0.691 + 10 * np.log10(ms(v) + 1e-20)
def join(at, pad=1.0):
    y = render(at - 0.4 - pad, at + 0.4 + pad); y = lfilter(b2, a2, lfilter(b1, a1, y, axis=0), axis=0); c = int(round((0.4 + pad) * sr)); w = int(0.4 * sr)
    return lufs(y[c - w:c]), lufs(y[c:c + w])
times = None
for i, a in enumerate(sys.argv):
    if a == '--times': times = [float(v) for v in sys.argv[i + 1].split(',')]
rows = [(e['at'], e['bars'], bool(e.get('cue'))) for e in m['edits'][1:]] if times is None else [(t, None, None) for t in times]
def win(t0):
    y = render(t0 - 1.0, t0 + 0.4); y = lfilter(b2, a2, lfilter(b1, a1, y, axis=0), axis=0); return lufs(y[sr:])
bar = m['grid']['bar_s']
for i, e in enumerate(m['edits'][1:] if times is None else [{'at': t} for t in times]):
    at = e['at']; b, a = join(at)
    d_out = e['cue']['out_from'] if e.get('cue') else at - bar      # last outgoing downbeat played at full level
    bl = win(d_out)
    print(f"at {at:9.4f} bars {e.get('bars')} cue={bool(e.get('cue'))} strict400: before {b:6.2f} after {a:6.2f} step {a - b:+.2f} | "
          f"barline400: out@{d_out:.4f} {bl:6.2f} in@{at:.4f} {a:6.2f} step {a - bl:+.2f} LU{' (duck)' if duck else ''}")
def join1(at):
    y = render(at - 3, at + 3); y = lfilter(b2, a2, lfilter(b1, a1, y, axis=0), axis=0); c = 3*sr
    return lufs(y[c-sr:c]), lufs(y[c:c+sr])
print('--- 1s K-weighted either side; and raw RMS 1s')
for e in (m['edits'][1:] if times is None else [{'at': t} for t in times]):
    at=e['at']; b,a=join1(at); y=render(at-1,at+1); rb=10*np.log10(ms(y[:sr])+1e-20); ra=10*np.log10(ms(y[sr:])+1e-20)
    print(f"at {at:9.4f} 1sK step {a-b:+.2f} | rawRMS1s step {ra-rb:+.2f}")
print('gainKeys', m.get('gainKeys'))

if '--scan' in sys.argv:
  for at in (240.0523,587.9211):
    y=render(at-3,at+9); y=lfilter(b2,a2,lfilter(b1,a1,y)); w=int(0.4*sr)
    L=[lufs(y[i:i+w]) for i in range(0,len(y)-w,w)]
    st=[round(L[i+1]-L[i],2) for i in range(len(L)-1)]
    print('scan',at,'400ms levels',[round(v,1) for v in L]); print(' max|step|',max(map(abs,st)))

print('--- cue metric (B087 row6209): 1s raw RMS [out_from-1,out_from] vs [at,at+1], plus 1s strict either side')
for e in m['edits'][1:]:
    if not e.get('cue'): continue
    at=e['at']; of=e['cue']['out_from']
    yo=render(of-1,of); yi=render(at,at+1); yb=render(at-1,at)
    r=lambda v:10*np.log10(ms(v)+1e-20)
    print(f"cue at {at:.4f} bars {e['bars']} out_from {of:.4f}: pre-fade {r(yo):.2f} in {r(yi):.2f} step {r(yi)-r(yo):+.2f} dB | strict1s before {r(yb):.2f} step {r(yi)-r(yb):+.2f}")
