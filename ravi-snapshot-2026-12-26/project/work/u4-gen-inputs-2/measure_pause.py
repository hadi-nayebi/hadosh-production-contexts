"""U4-GEN-INPUTS-2: measure a pause in the 1962-basis voice (unit4-ravi-v2/work/audio/u4-v2-voice.wav).
Silence = 10 ms RMS windows below a level; reports the gap containing T (s) at levels -50..-30 dBFS and
relative to peak, plus speech offset/onset frames (30 fps). Also checks a sample range is silent (--silent A B)."""
import sys, wave, numpy as np
w = wave.open('unit4-ravi-v2/work/audio/u4-v2-voice.wav'); sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
raw = np.frombuffer(w.readframes(w.getnframes()), np.uint8)
if sw == 3:
    b = raw.reshape(-1, 3).astype(np.int32); v = (b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)); v = np.where(v >= 1 << 23, v - (1 << 24), v)
else:
    v = np.frombuffer(raw.tobytes(), {2: np.int16, 4: np.int32}[sw])
x = v.astype(np.float64).reshape(-1, ch).mean(1)
x /= float(2 ** (8 * sw - 1)); hop = sr // 100
m = len(x) // hop; rms = np.sqrt((x[:m * hop].reshape(m, hop) ** 2).mean(1)); db = 20 * np.log10(rms + 1e-12)
print(f'sr {sr} ch {ch} samples {len(x)} = {len(x)/sr:.3f} s = {len(x)/sr*30:.1f} frames; peak {20*np.log10(np.abs(x).max()):.2f} dBFS; floor (p5 of windows) {np.percentile(db,5):.1f} dBFS')
a = sys.argv[1:]
if a[0] == '--silent':
    s0, s1 = int(a[1]), int(a[2]); seg = x[s0:s1]
    print(f'samples {s0}-{s1} ({s0/sr:.3f}-{s1/sr:.3f} s): max |x| {20*np.log10(np.abs(seg).max()+1e-12):.1f} dBFS, rms {20*np.log10(np.sqrt((seg**2).mean())+1e-12):.1f} dBFS')
    # distance to nearest speech (> -40 dBFS window)
    sp = np.nonzero(db > -40)[0] * hop
    before = sp[sp < s0].max(); after = sp[sp >= s1].min()
    print(f'nearest speech window > -40 dBFS: ends {(before+hop)/sr:.3f} s, starts {after/sr:.3f} s; margins {(s0-before-hop)/sr:.3f} s / {(after-s1)/sr:.3f} s')
else:
    T = float(a[0]); i = int(T * 100)
    for lev in (-55, -50, -45, -40, -38, -35, -30):
        sp = db > lev
        if sp[i]: print(f'{lev} dBFS: T is inside speech'); continue
        s = i
        while s > 0 and not sp[s - 1]: s -= 1
        e = i
        while e < m and not sp[e]: e += 1
        print(f'{lev:>4} dBFS: offset {s/100:.2f} s (f{s/100*30:.1f})  onset {e/100:.2f} s (f{e/100*30:.1f})  gap {(e-s)/100:.2f} s')
