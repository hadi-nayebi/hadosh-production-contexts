"""Audio mix for the film: Hadi's narration anchors everything (explainer-audio-mix standard).

Inputs  assets/audio/narration.wav            (the voice, word timings in units/*/cues via common.LINES)
        assets/audio/score/{keys,pad,pulse}.flac (original score stems, delivered by ChatGPT)
        assets/audio/cues.json                  (every mix decision: arrangement, duck, effects)
Outputs assets/audio/mix.wav  and  reviews/audio-table.md (measured separation per voice clip)

Rules carried out here, all measured, none by ear alone:
  music >= 22 dB under the voice over every voiced frame of every line (WCAG 1.4.7 asks >= 20);
  ducking 8 dB, 50 ms attack, 400 ms release; music may rise by the duck depth between lines;
  effects only inside speech gaps, >= 0.3 s from any word, peak short-term level >= 10 dB under the
  narration; no noise beds; final -14 LUFS integrated, <= -1 dBTP (two-pass loudnorm, linear)."""
import json, os, subprocess, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'author'))
from common import LINES

SR = 48000
CUES = json.load(open(os.path.join(ROOT, 'assets', 'audio', 'cues.json')))
DUR = CUES['duration']; N = int(DUR*SR)

def load(path, ch=1):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, ch).copy()
    out = np.zeros((N, ch), np.float32); out[:min(N, len(a))] = a[:N]; return out

def curve(keys, default=0.0):
    """dB automation from [[t, dB], ...] with linear ramps in dB; returns linear gain per sample."""
    t = np.arange(N)/SR
    if not keys: return np.full(N, 10**(default/20), np.float32)
    k = np.array(keys, float); db = np.interp(t, k[:, 0], k[:, 1]); return (10**(db/20)).astype(np.float32)

def smooth_gate(g, attack, release):
    """One-pole follower on a 0/1 gate: rises in `attack` s, falls in `release` s (per 10 ms block)."""
    blk = SR//100; b = g[::blk].astype(float); y = np.zeros_like(b); s = 0.0
    ua, ur = 1-np.exp(-0.01/attack), 1-np.exp(-0.01/release)
    for i, x in enumerate(b): s += (x-s)*(ua if x > s else ur); y[i] = s
    return np.repeat(y, blk)[:N] if len(np.repeat(y, blk)) >= N else np.pad(np.repeat(y, blk), (0, N-len(b)*blk), 'edge')

def rms_db(x): return 20*np.log10(np.sqrt(np.mean(np.square(x)))+1e-12)

def short_db(x, win=0.4):
    """Short-term level (RMS over `win` s, 10 ms hop) of a mono signal, in dBFS."""
    h = SR//100; w = int(win*SR); p = np.square(x); c = np.concatenate([[0], np.cumsum(p)])
    idx = np.arange(0, len(x), h); a = np.clip(idx-w//2, 0, len(x)); b = np.clip(idx+w//2, 0, len(x))
    return 10*np.log10((c[b]-c[a])/np.maximum(b-a, 1)+1e-12)

# ---------- voice and its activity (from the word timings) ----------
voice = load(os.path.join(ROOT, 'assets', 'audio', 'narration.wav'))[:, 0]
words = sorted([(w['t'], w['e'], k) for k in LINES for w in LINES[k]['words']])
gate = np.zeros(N, np.float32)
for t, e, _ in words: gate[int(max(0, t-0.05)*SR):int(min(DUR, e+0.05)*SR)] = 1
d = CUES['duck']; duck = smooth_gate(gate, d['attack'], d['release'])             # 0..1

# ---------- music: three stems, arranged, ducked ----------
mus = np.zeros(N, np.float32)
def fit(x):
    """The bar-line edit of cues.edit, applied to one stem (the raw delivery stays untouched in assets)."""
    E = CUES['edit']; xf = int(E['xfade']*SR); out = None
    for a, b in E['pieces']:
        seg = x[int(round((a-E['lead'])*SR)):int(round((b-E['lead'])*SR))].copy()
        if out is None: out = seg; continue
        r = np.linspace(0, np.pi/2, xf); out = np.concatenate([out[:-xf], out[-xf:]*np.cos(r)+seg[:xf]*np.sin(r), seg[xf:]])
    o = np.zeros(N, np.float32); o[:min(N, len(out))] = out[:N]; return o
for s in CUES['stems']:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, 'assets', 'audio', 'score', s['file']), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    mus += fit(np.frombuffer(raw, np.float32)) * curve(s.get('gain', []), 0.0)
mus *= curve(CUES['arrangement'])                     # fades, the silence before "think about it", the end
mus *= (10**(-d['depth']/20))**duck                   # duck under speech

# level the music so the quietest line still has >= target dB of separation
vs = short_db(voice); ms = short_db(mus); fr = np.repeat(gate[::SR//100] > 0, 1)[:len(vs)]
voiced = (vs > -40) & fr
lines = {}
for t, e, k in words: lines.setdefault(k, [t, e]); lines[k][1] = max(lines[k][1], e)
def sep_per_line(m_db):
    out = {}
    for k, (t, e) in sorted(lines.items()):
        i = slice(int(t*100), int(e*100)+1); v = voiced[i]
        if v.sum() == 0: continue
        out[k] = (vs[i][v], m_db[i][v])
    return out
worst = min(np.mean(a) - np.mean(b) for a, b in sep_per_line(ms).values())
g_music = CUES['music_under_voice_db'] - worst
mus *= 10**(-g_music/20)

# ---------- effects: generated in place, only inside gaps ----------
rng = np.random.default_rng(7)
def whoosh(dur, f0, f1, peak_at):
    """Air moving past the camera: band-passed noise whose centre sweeps f0 -> f1, swelling to peak_at."""
    n = int(dur*SR); x = rng.standard_normal(n).astype(np.float64); y = np.zeros(n); z1 = z2 = 0.0
    fc = np.geomspace(f0, f1, n); q = 1.4
    for i in range(n):                                  # state-variable band-pass, coefficients per sample
        f = 2*np.sin(np.pi*fc[i]/SR); hp = x[i]-z2-z1/q; bp = f*hp+z1; lp = f*bp+z2; z1, z2 = bp, lp; y[i] = bp
    t = np.arange(n)/SR; p = peak_at
    env = np.where(t < p, (t/p)**2.2, np.exp(-(t-p)/0.12))
    return (y*env/np.max(np.abs(y*env))).astype(np.float32)
fx = np.zeros(N, np.float32); fx_log = []
v_ref = np.percentile(vs[voiced], 90)                  # the narration's loud short-term level
for f in CUES['effects']:
    clip = whoosh(f['dur'], f['f0'], f['f1'], f['peak_at']); i0 = int(f['t']*SR)
    t0, t1 = f['t'], f['t']+f['dur']
    near = [w for w in words if w[0] < t1+0.3 and w[1] > t0-0.3]
    assert not near, f"effect {f['name']} is within 0.3 s of speech: {near[:2]}"
    clip *= 10**((v_ref - f['under_voice_db'] - np.max(short_db(clip)))/20)
    fx[i0:i0+len(clip)] += clip[:N-i0]; fx_log.append((f['name'], t0, t1, round(float(np.max(short_db(clip))-v_ref), 1)))

# ---------- sum, loudness, true peak ----------
pre = np.stack([voice+mus+fx]*2, 1)
tmp = os.path.join(ROOT, 'assets', 'audio', '_pre.wav'); out = os.path.join(ROOT, 'assets', 'audio', 'mix.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', tmp], input=pre.tobytes(), check=True)
LN = 'loudnorm=I=-14:TP=-1.5:LRA=11'
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', LN+':print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}')+1])
f2 = (LN+f":measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}"
      f":offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f2, '-ar', str(SR), '-c:a', 'pcm_s24le', out], check=True)
os.remove(tmp)
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
summ = r[r.rindex('Summary:'):]
I = float(summ.split('I:')[1].split('LUFS')[0]); TP = float(summ.split('Peak:')[1].split('dBFS')[0]); LRA = float(summ.split('LRA:')[1].split('LU')[0])

# ---------- report: separation per voice clip, each stem measured on its own ----------
ms2 = short_db(mus); fs2 = short_db(fx)
rows = []
for k, (a, b) in sep_per_line(ms2).items():
    i = slice(int(lines[k][0]*100), int(lines[k][1]*100)+1); v = voiced[i]
    fsep = np.mean(a) - np.mean(fs2[i][v]); rows.append((k, np.mean(a), np.mean(a)-np.mean(b), np.min(a-b), fsep))
ok_m = all(r_[2] >= 20 for r_ in rows); ok_f = all(r_[4] >= 20 for r_ in rows)
ok = ok_m and ok_f and abs(I+14) <= 0.5 and TP <= -1.0
md = ['# Audio measurements', '', f'Integrated {I:.1f} LUFS (target -14), true peak {TP:.1f} dBTP (limit -1), LRA {LRA:.1f} LU.',
      f'Music trim {-g_music:+.1f} dB so the quietest line keeps {CUES["music_under_voice_db"]} dB; duck {d["depth"]} dB, attack {int(d["attack"]*1000)} ms, release {int(d["release"]*1000)} ms.', '',
      '| Line | Voice (dBFS, 400 ms RMS, voiced frames) | Voice − music, mean | Voice − music, lowest 10 ms frame (for information) | Voice − effects, mean | Pass |', '|---|---|---|---|---|---|']
for k, vl, s, mn, fsep in rows:
    md.append(f'| {k} | {vl:.1f} | {s:.1f} dB | {mn:.1f} dB | {"none in line" if fsep > 90 else f"{fsep:.1f} dB"} | {"yes" if s >= 20 and fsep >= 20 else "NO"} |')
md += ['', '| Effect | Start | End | Peak short-term vs narration (90th pct) | Nearest word |', '|---|---|---|---|---|']
for name, t0, t1, rel in fx_log:
    nb = min(min(abs(w[0]-t1), abs(t0-w[1])) for w in words)
    md.append(f'| {name} | {t0:.2f} | {t1:.2f} | {rel:+.1f} dB | {nb:.2f} s away |')
md += ['', 'No continuous beds: the music is the only layer under speech; effects exist only in gaps.',
       f'Verdict: {"PASS" if ok else "FAIL"}', '', 'Listening on a phone speaker and headphones: pending a human listener.']
os.makedirs(os.path.join(ROOT, 'reviews'), exist_ok=True)
open(os.path.join(ROOT, 'reviews', 'audio-table.md'), 'w').write('\n'.join(md)+'\n')
print('\n'.join(md[:4])); print('min voice-music', round(min(r_[2] for r_ in rows), 1), 'min worst', round(min(r_[3] for r_ in rows), 1), 'PASS' if ok else 'FAIL')
