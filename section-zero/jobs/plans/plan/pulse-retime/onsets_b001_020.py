# Waveform-onset refinement of pulse target words, B021-B035 (read-only; run via render_slot.sh).
# Scene time = clip time[0] + sample/sr (audio.js: sourceStart 0 for all these clips).
# Vosk word starts come from scratch-final/audio/work/vosk_raw.json (clip-relative).
import json, wave, sys, numpy as np
from scipy.signal import butter, sosfilt
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P = '/home/hatch/workspace/section-zero/polish/'
SC = P + 'pipeline/wt/system/scenes/'
OUT = P + 'plans/plan/pulse-retime/plots/'
root = json.load(open(SC + 'section-zero-b001-035.final.json'))
clips = {}
for f in ['b006-010', 'b016-020']:
    d = json.load(open(SC + 'section-zero/' + f + '.json'))
    for run in d['audio_runs'].values():
        for c in run: clips[c['id']] = c
vr = json.load(open(P + 'scratch-final/audio/work/vosk_raw.json'))
vkey = {'voice-07': 'B007_voice_language-models', 'voice-10': 'voice-10-revised', 'voice-16': 'size-voice', 'voice-17': 'era-voice-17', 'voice-20': 'closing-voice-20', 'voice-09': 'voice-09'}
# (beat, word as in script, clip id, vosk word, occurrence, stressed syllable note)
T = [
 ('B007', 'numbers', 'voice-07', 'numbers', 0, 'NUM-bers: 1st'),
 ('B009', 'canoe', 'voice-09', 'canoe', 0, 'ca-NOE: 2nd'),
 ('B009', 'yacht', 'voice-09', 'yacht', 0, 'one syllable'),
 ('B009', 'galleon', 'voice-09', 'galleon', 0, 'GAL-leon: 1st'),
 ('B010', 'four', 'voice-10', 'for', 0, 'one syllable /f/'),
 ('B010', 'yacht', 'voice-10', 'yacht', 0, 'one syllable'),
 ('B017', 'galleon', 'voice-17', 'galleon', 0, 'GAL-leon: 1st'),
 ('B017', 'size', 'voice-17', 'size', 0, 'one syllable /s/'),
 ('B020', 'galleon', 'voice-20', 'galleon', 0, 'GAL-leon: 1st'),
]
def load(path):
    w = wave.open(path); sr = w.getframerate(); sw = w.getsampwidth(); n = w.getnframes(); raw = w.readframes(n)
    if sw == 2: x = np.frombuffer(raw, '<i2').astype(np.float64) / 32768
    elif sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16); v[v >= 1 << 23] -= 1 << 24; x = v / float(1 << 23)
    else: raise SystemExit('sw')
    if w.getnchannels() > 1: x = x.reshape(-1, w.getnchannels()).mean(1)
    return x, sr
res = []
for beat, word, cid, vw, occ, note in T:
    c = clips[cid]; a = root['assets'][c['asset']]; src = a['src'] if isinstance(a, dict) else a
    x, sr = load(SC + src); t0 = c['time'][0] + c.get('sourceStart', 0) * 0
    key = vkey.get(cid, c['asset'])
    if key not in vr:
        alt = [k for k in vr if k.lower().startswith(c['asset'].replace('line-', '').upper())]; key = alt[0] if alt else key
    ws = [w for w in vr.get(key, []) if w['w'] == vw]
    if not ws: print('NO VOSK', beat, word, key, [w['w'] for w in vr.get(key, [])]); continue
    w = ws[occ]; prev = [q for q in vr[key] if q['e'] <= w['s'] + 1e-6]
    # band 300-4000 Hz envelope (speech), 2 ms hop, 10 ms window; plus >2 kHz for fricatives/bursts
    sos = butter(4, [100, 6000], 'band', fs=sr, output='sos'); y = sosfilt(sos, x)
    soh = butter(4, 2000, 'high', fs=sr, output='sos'); yh = sosfilt(soh, x)
    hop = int(sr * 0.002); win = int(sr * 0.010)
    def env(s):
        n = (len(s) - win) // hop
        return np.array([np.sqrt(np.mean(s[i*hop:i*hop+win]**2) + 1e-12) for i in range(n)])
    lo = max(0, w['s'] - 0.35); hi = min(len(x)/sr, w['s'] + 0.45)
    i0, i1 = int(lo*sr), int(hi*sr)
    E = 20*np.log10(env(y[i0:i1])); H = 20*np.log10(env(yh[i0:i1]))
    tt = lo + np.arange(len(E))*0.002 + 0.005
    fig, ax = plt.subplots(3, 1, figsize=(12, 7), sharex=True)
    ts = lo + np.arange(i1-i0)/sr
    ax[0].plot(ts + t0, x[i0:i1], lw=0.4); ax[1].plot(tt + t0, E, label='100-6k dB'); ax[1].plot(tt + t0, H, label='>2k dB'); ax[1].legend()
    f, tsp, S = None, None, None
    ax[2].specgram(x[i0:i1], NFFT=int(sr*0.012), Fs=sr, noverlap=int(sr*0.010), xextent=(lo+t0, hi+t0), cmap='magma'); ax[2].set_ylim(0, 8000)
    for q in vr[key]:
        if lo <= q['s'] <= hi:
            for a_ in ax: a_.axvline(q['s'] + t0, color='g', lw=0.8)
            ax[0].text(q['s'] + t0, ax[0].get_ylim()[1]*0.8, q['w'], color='g')
    ax[0].set_xticks(np.arange(round(lo+t0, 1), hi+t0, 0.05), minor=True); [a_.grid(True, which='both', alpha=0.3) for a_ in ax]
    ax[0].set_title(f'{beat} "{word}" clip {cid} start {t0:.3f} | vosk {w["s"]+t0:.3f} | {note}')
    fn = f'{beat}_{word.replace(" ", "_").replace("(", "").replace(")", "")}.png'; plt.tight_layout(); plt.savefig(OUT + fn, dpi=80); plt.close()
    # print envelope near vosk start for numeric reading
    sel = (tt >= w['s'] - 0.2) & (tt <= w['s'] + 0.2)
    rows = ' '.join(f'{t+t0:.3f}:{e:.0f}/{h:.0f}' for t, e, h in zip(tt[sel][::5], E[sel][::5], H[sel][::5]))
    res.append(dict(beat=beat, word=word, clip=cid, clip_start=t0, vosk=round(w['s']+t0, 3), prev=[q['w'] for q in prev[-2:]], png=fn))
    print(beat, word, 'vosk', round(w['s']+t0, 3), 'prev', [q['w'] for q in prev[-2:]], '\n  ', rows, flush=True)
json.dump(res, open(OUT + 'onsets_raw.json', 'w'), indent=1)

