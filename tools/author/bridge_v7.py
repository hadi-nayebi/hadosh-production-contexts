# Authoring aid (round 19): a PROVISIONAL take for script v7 (plan/script-v7.txt) built from the v6 take, while the v7 take
# (HQ s-claude-q4-010) is recorded, so the acts can be choreographed on real voice, pace and pauses now.
# Every v7 word the v6 take speaks keeps its v6 audio; the gap after a word is cut to at most CAP s (0.45 s inside a line,
# 0.5 s after a sentence, 0.8 s at a [break]) as asked of the new take; words new in v7 are silence at the v6 mean pace.
# Output: assets/voice/v7-bridge.wav and assets/voice/v7-bridge-words.json (marked provisional). Replaced by the real take.
import json, re, difflib, subprocess, numpy as np
ROOT = '/home/claude/q4/wt/'; SR = 48000
v6 = json.load(open(ROOT + 'assets/voice/Quadrillion-v6-take01-words.json')); W6 = v6['words']
pcm = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', ROOT + 'assets/voice/Quadrillion-v6-take01.flac', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
A = np.frombuffer(pcm, dtype=np.int16)
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower().replace('’', "'"))
toks = lambda s: re.findall(r"[A-Za-z0-9'’]+(?:\.\.\.)?[?.!,:;]?", s)
src = [l.strip() for l in open(ROOT + 'plan/script-v7.txt') if l.strip()]
v7, brk = [], set()
for l in src:
    if l == '[break]': brk.add(len(v7) - 1); continue
    v7 += toks(l)
a, b = [norm(w['word']) for w in W6], [norm(w) for w in v7]
spw = float(np.mean([w['end'] - w['start'] for w in W6])); gapw = 0.07
def cap(j):   # the longest pause allowed after v7 word j
    return 0.8 if j in brk else (0.5 if v7[j][-1] in '.?!' else (0.3 if v7[j][-1] in ',:;' else 0.12))
src6 = [None]*len(v7)
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if op == 'equal':
        for i, j in zip(range(i1, i2), range(j1, j2)): src6[j] = i
out, chunks, t = [], [], 0.25
chunks.append(np.zeros(int(SR*t), np.int16))
for j, w in enumerate(v7):
    i = src6[j]
    if i is not None:
        s, e = W6[i]['start'], W6[i]['end']
        nxt = W6[i+1]['start'] if i + 1 < len(W6) else e + 0.3
        gap = min(nxt - e, cap(j)) if (j + 1 < len(v7) and src6[j+1] == i + 1) else cap(j)
        seg = A[int(s*SR):int((e + min(gap, nxt - e))*SR)]
        pad = max(0.0, gap - (nxt - e))
        out.append({"word": w, "start": round(t, 4), "end": round(t + e - s, 4)})
        chunks.append(seg); t += len(seg)/SR
        if pad > 0: chunks.append(np.zeros(int(SR*pad), np.int16)); t += pad
    else:
        d = spw; g = cap(j) if w[-1] in '.?!,:;' else gapw
        out.append({"word": w, "start": round(t, 4), "end": round(t + d, 4), "new_in_v7": True})
        chunks.append(np.zeros(int(SR*(d + g)), np.int16)); t += d + g
chunks.append(np.zeros(int(SR*0.6), np.int16)); t += 0.6
Y = np.concatenate(chunks)
import wave
wv = wave.open(ROOT + 'assets/voice/v7-bridge.wav', 'wb'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(Y.tobytes()); wv.close()
json.dump({"take": "v7-bridge", "provisional": True, "audio": "v7-bridge.wav", "duration": round(len(Y)/SR, 3),
           "method": "v6 take01 audio for every word v7 shares with it, pauses cut to the v7 request (0.12 s between words, 0.3 at a comma, 0.5 after a sentence, 0.8 at a break); words new in v7 are silence at the v6 mean pace (%.3f s per word)" % spw,
           "words": out}, open(ROOT + 'assets/voice/v7-bridge-words.json', 'w'), indent=1)
print('words', len(out), 'new', sum(1 for o in out if o.get('new_in_v7')), 'duration', round(len(Y)/SR, 2))
