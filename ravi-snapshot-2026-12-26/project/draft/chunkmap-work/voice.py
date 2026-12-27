# Voice activity per film frame (30 fps) from a 16 kHz mono mix: speech-band (300-3400 Hz) energy
# relative to the bed. Used only to keep chunk boundaries off spoken words and to find cue onsets.
import numpy as np, wave, csv
P = '/home/hatch/workspace/projects/section-zero-blender/'


def load(path):
    w = wave.open(path)
    return np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float64) / 32768, w.getframerate()


def activity(path):
    x, sr = load(path)
    hop = sr // 30
    n = len(x) // hop
    fr = x[:n * hop].reshape(n, hop) * np.hanning(hop)
    spec = np.abs(np.fft.rfft(fr, axis=1)) ** 2
    f = np.fft.rfftfreq(hop, 1 / sr)
    band = spec[:, (f > 300) & (f < 3400)].sum(1)
    low = spec[:, (f > 40) & (f < 250)].sum(1) + 1e-12
    e = 10 * np.log10(band + 1e-12)
    # adaptive floor: rolling 10th percentile over 4 s
    floor = np.array([np.percentile(e[max(0, i - 60):i + 60], 10) for i in range(n)])
    act = e > floor + 9
    # close 1-2 frame gaps, drop 1-2 frame blips
    for _ in range(2):
        a = act.copy()
        a[1:-1] |= act[:-2] & act[2:]
        act = a
    return act


def onsets(act, min_gap=14):
    out = []; gap = min_gap
    for i, v in enumerate(act):
        if v:
            if gap >= min_gap:
                out.append((i + 1, gap))  # 1-based film frame, preceding silence length
            gap = 0
        else:
            gap += 1
    return out


def cue_starts(unit):
    rows = [r for r in csv.DictReader(open(P + 'work/cut16/Guide/Words.csv', encoding='utf-8-sig')) if r['Unit'] == unit]
    c = {}
    for r in rows:
        c.setdefault(r['Cue'], []).append((int(r['Local frame']), r['Word']))
    return c
