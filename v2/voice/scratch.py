"""Scratch narration + cue times for v2 until the new takes arrive. Kept/edited lines reuse the r3 take,
time-stretched to the target pace; new lines are silent placeholders at the target pace. Writes
words_v2.json (film time of every word, line ends) and scratch.wav (mono 48 kHz)."""
import json, re, subprocess, wave, numpy as np
SR = 48000; WPM = 165
S = json.load(open('/home/claude/q3d/plan/script-v2.json'))['lines']
st = json.load(open('/home/claude/work/audio/stems/stems.json'))
clips = {c['id']: c for c in st['clips']}
def load(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), {2: np.int16, 4: np.int32}[w.getsampwidth()]).astype(np.float32)
    return x / (32768 if w.getsampwidth() == 2 else 2147483648), w.getframerate()
V, vsr = load('/home/claude/work/audio/stems/voice.wav'); A, _ = load('/home/claude/work/audio/stems/agents.wav')
assert vsr == SR, vsr
def syl(w):
    w = re.sub(r'[^a-z]', '', w.lower()); n = len(re.findall(r'[aeiouy]+', w))
    if w.endswith('e') and n > 1 and not w.endswith('le'): n -= 1
    return max(1, n)
def trim(x):
    e = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); on = np.where(e > 0.01)[0]
    return x[on[0]:on[-1]] if len(on) else x
def stretch(x, f):
    open('/tmp/i.raw', 'wb').write(x.astype(np.float32).tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '/tmp/i.raw', '-af', f'rubberband=tempo={f:.4f}:pitch=1', '-f', 'f32le', '/tmp/o.raw'], check=True)
    return np.frombuffer(open('/tmp/o.raw', 'rb').read(), np.float32)
GAP = 0.35; GAP_Q = 0.6; GAP_UNIT = 0.9
out = np.zeros(int(SR * 260), np.float32); words = {}; t = 12.01
out[:int(SR * 12.0)] = A[:int(SR * 12.0)]          # the locked radio opening, unchanged
prev_unit = 1
for o in S:
    if o['id'].startswith('A'): continue
    if o['unit'] != prev_unit: t += GAP_UNIT - GAP; prev_unit = o['unit']
    m = re.match(r'(keep|edit) (L\d+)', o['status'])
    n = o['words']; target = n / WPM * 60
    if m:
        c = clips[m.group(2)]; x = trim(V[c['from']:c['to']])
        f = (len(x) / SR) / target if o['status'].startswith('keep') else 1.0
        if abs(f - 1) > 0.05: x = stretch(x, f)
        dur = len(x) / SR
        out[int(t * SR):int(t * SR) + len(x)] += x
    else:
        dur = target
    ws = o['spoken'].split(); sy = np.array([syl(w) for w in ws], float); cum = np.concatenate([[0], np.cumsum(sy)]) / sy.sum()
    words[o['id']] = [[w, round(t + cum[i] * dur, 3)] for i, w in enumerate(ws)]
    words[o['id'] + '_end'] = round(t + dur, 3)
    gap = GAP_Q if o['spoken'].rstrip().endswith('?') or o['id'] in ('N09', 'N21') else GAP
    t += dur + gap
end = t + 3.0
words['_end'] = round(end, 2)
json.dump(words, open('words_v2.json', 'w'), indent=0)
w = wave.open('scratch.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out[:int(end * SR)], -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print('film length', round(end, 2))
for k in ['N01', 'N10', 'N11', 'N22', 'N23', 'N31', 'N32', 'N35']: print(k, words[k][0][1], words[k + '_end'])
