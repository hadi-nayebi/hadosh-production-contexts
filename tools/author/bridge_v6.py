# Authoring aid (round 16): a PROVISIONAL word-timing sheet for script v6, built from the v5 take (HQ s-claude-q4-006) while the
# v6 take (HQ s-claude-q4-007) is recorded, so the acts are choreographed on real pace and pauses. Every v6 word that the v5 take
# speaks keeps the v5 timing (shifted by what was inserted or removed before it); words new in v6 get the v5 take's own mean pace
# (seconds per word, measured) with its own mean sentence gap. Output: assets/voice/v6-bridge-words.json (marked provisional).
# Usage: python3 tools/author/bridge_v6.py /path/to/Quadrillion-v5-take01.json
import json, re, sys, difflib
ROOT = '/home/claude/q4/wt/'
v5 = json.load(open(sys.argv[1])); W5 = v5['words']
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower().replace('’', "'"))
toks = lambda s: re.findall(r"[A-Za-z0-9'’]+(?:\.\.\.)?[?.!,:;]?", s)
v6 = toks(' '.join(l.strip() for l in open(ROOT + 'plan/script-v6.txt') if l.strip() and l.strip() != '[break]'))
a, b = [norm(w['word']) for w in W5], [norm(w) for w in v6]
spw = sum(w['end'] - w['start'] for w in W5)/len(W5); gapw = 0.07
gaps = [W5[i+1]['start'] - W5[i]['end'] for i in range(len(W5)-1) if W5[i]['word'][-1] in '.?!']
sgap = sorted(gaps)[len(gaps)//2]
out, shift = [], 0.0
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == 'equal':
        for i, j in zip(range(i1, i2), range(j1, j2)):
            out.append({"word": v6[j], "start": round(W5[i]['start'] + shift, 4), "end": round(W5[i]['end'] + shift, 4)})
        continue
    t0 = (out[-1]['end'] if out else 0.0)
    t1 = W5[i2]['start'] + shift if i2 < len(W5) else t0   # where the next kept word starts now
    removed = (W5[i2-1]['end'] - W5[i1]['start'] + sgap) if i2 > i1 else 0.0
    t = t0 + (sgap if out and out[-1]['word'][-1] in '.?!,:;' else gapw)
    for j in range(j1, j2):
        out.append({"word": v6[j], "start": round(t, 4), "end": round(t + spw, 4)}); t += spw + gapw
        if v6[j][-1] in '.?!': t += sgap - gapw
    inserted = (t - t0) if j2 > j1 else 0.0
    shift += inserted - removed
dur = out[-1]['end'] + 0.6
json.dump({"take": "v6-bridge", "provisional": True, "audio": "v6-provisional-silence.wav", "duration": round(dur, 3),
           "method": "v5 take01 word times for every word v6 shares with it; new words at the v5 take's mean pace (%.3f s per word, sentence gap %.2f s)" % (spw, sgap),
           "words": out}, open(ROOT + 'assets/voice/v6-bridge-words.json', 'w'), indent=1)
print('words', len(out), 'duration', round(dur, 2))
