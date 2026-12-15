# Authoring aid: re-paces take01 by MEANING, without touching a single spoken sound.
# Why: the generated take put exactly 0.56 s of digital silence between every two sentences (30 of 36 gaps), plus one
# 2.16 s silence in the middle of "The word boat ... led you there". A person explaining something to a friend pauses
# longer after a fact that should land, briefly between items of a list, and hardly at all inside a sentence. The review
# of round 5 heard the uniform gaps as mechanical and the 2.16 s hole as a stall.
# How: every edit lies inside a run of digital silence (asserted below), so only silence is shortened or lengthened:
# no word, breath or tail is cut, and nothing is sped up or slowed down (Hadi, Dec 14: no sped or slowed takes).
# Output: assets/voice/Quadrillion-v4-take01-paced.flac and -paced-words.json (the edit list and its reasons go into the
# words file, and cues_v4.py copies them into cues.json, so every pause in the film has a written reason).
import json, subprocess, numpy as np, sys
ROOT = '/home/claude/q4/wt/'
SRC = ROOT + 'assets/voice/Quadrillion-v4-take01'
SR = 48000
words = json.load(open(SRC + '-words.json'))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC + '.flac', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.int16).copy()
# target silence (seconds of digital zero) after the word that ends each phrase, keyed by "last word | next word"
Q, LAND, BIG, FLOW, LIST, ACT = 0.75, 0.85, 0.95, 0.6, 0.45, 1.2
PACE = {
 "know|Every":        (Q,    "a question to the viewer: a beat to wonder before the answer"),
 "processed|A":       (BIG,  "the headline number lands before the definition starts"),
 "one|And":           (FLOW, "the definition flows into whose count it is"),
 "count|In":          (FLOW, "one thought continues: whose count, then how fast"),
 "times|How":         (LAND, "three hundred times should land before the yardstick question"),
 "that|All":          (Q,    "a question to the viewer: a beat to wonder"),
 "tokens|So":         (LAND, "three hundred trillion lands before the comparison"),
 "that|Much":         (LAND, "ten times that lands before the honest caveat"),
 "again|So":          (ACT,  "end of act 1 (a written break)"),
 "go|Each":           (Q,    "a question to the viewer: a beat to wonder"),
 "job|A":             (FLOW, "the general idea, then its first example"),
 "answer|A":          (LIST, "items of one list flow together"),
 "summary|A":         (LIST, "items of one list flow together"),
 "another|Electricity": (LAND, "the list ends; a new idea, the comparison, begins"),
 "factory|Tokens":    (FLOW, "the comparison continues on the other side"),
 "work|If":           (FLOW, "the comparison leads into its meaning"),
 "minds|How":         (ACT,  "end of act 2 (a written break)"),
 "begin|The":         (Q,    "a question to the viewer: a beat to wonder"),
 "Need|People":       (LAND, "the paper's title lands"),
 "language|One":      (FLOW, "the hope, then the way in"),
 "word|A":            (FLOW, "the way in, then the team"),
 "attention|Before":  (LAND, "the one idea, attention, lands before it is explained"),
 "most|Try":          (FLOW, "the explanation turns straight into the example"),
 "the|You":           (1.0,  "SOFT.md: a real pause after 'I tied my boat at the...' so the viewer can answer"),
 "dock|The":          (FLOW, "the answer, then why"),
 "boat|led":          (0.3,  "inside one sentence: a slight stress on 'boat', not a stop (was a 2.16 s hole)"),
 "there|Change":      (FLOW, "the example continues with one word changed"),
 "post|Tested":       (BIG,  "the example ends; back to the story of the paper"),
 "records|They":      (FLOW, "the result, then the name"),
 "text|That":         (LAND, "from 2017 to today: a step in time"),
 "today|The":         (0.55, "the T in ChatGPT is the punchline of the same thought"),
 "Transformer|In":    (ACT,  "end of act 3 (a written break)"),
 "jobs|Along":        (LAND, "the long series line lands before what the viewer gets"),
 "it|And":            (LAND, "a turn towards the next film"),
 "simple|how":        (1.0,  "SOFT.md: a real pause before the last question"),
}
W = words['words']
def zero_run(t0, t1):
    a, b = int(t0 * SR), int(t1 * SR)
    seg = x[a:b] == 0
    # longest zero run inside [a, b)
    best, cur, bs = (0, 0), 0, 0
    for i, z in enumerate(seg):
        if z:
            if cur == 0: bs = i
            cur += 1
            if cur > best[1] - best[0]: best = (bs, bs + cur)
        else: cur = 0
    return a + best[0], a + best[1]   # sample indices
edits = []   # (take time at the middle of the silence, delta seconds, key, why)
used = set()
for i in range(len(W) - 1):
    key = W[i]['word'].strip('.?!,:;') + '|' + W[i + 1]['word'].strip('.?!,:;')
    if key not in PACE or key in used: continue
    z0, z1 = zero_run(W[i]['end'] - 0.1, W[i + 1]['start'] + 0.1)
    if z1 - z0 < 0.2 * SR: continue
    used.add(key)
    tgt, why = PACE[key]
    edits.append((z0, z1, tgt, key, why))
missing = set(PACE) - used
assert not missing, missing
# build the paced take: copy speech, resize each zero run to its target (keep 20 ms of the original zero at each edge)
out, pos, shift = [], 0, []
for z0, z1, tgt, key, why in edits:
    a, b = z0 + int(0.02 * SR), z1 - int(0.02 * SR)   # keep 20 ms of the original zero at each edge
    assert np.all(x[a:b] == 0), key
    n = int(round(tgt * SR)) - int(0.04 * SR)        # the kept edges count towards the target
    out.append(x[pos:a]); out.append(np.zeros(n, np.int16)); pos = b
    shift.append((b / SR, (n - (b - a)) / SR))
out.append(x[pos:])
y = np.concatenate(out)
def mapt(t):
    return t + sum(d for (zend, d) in shift if zend <= t + 1e-6)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'flac',
                SRC + '-paced.flac'], input=y.tobytes(), check=True)
nw = []
for w in W:
    nw.append(dict(w, start=round(mapt(w['start']), 3), end=round(mapt(w['end']), 3)))
total_old, total_new = len(x) / SR, len(y) / SR
nwords = len(W)
speech = sum(w['end'] - w['start'] for w in W)
P = dict(words, audio='Quadrillion-v4-take01-paced.flac', duration=round(total_new, 3), words=nw,
         pacing={"why": ("re-paced by meaning from take01: only digital silence between phrases is resized; every spoken sound "
                         "is the original sample for sample"),
                 "edits": [{"after": k, "was": round((z1 - z0) / SR, 3), "now": t, "why": why} for (z0, z1, t, k, why) in edits],
                 "duration_was": round(total_old, 3), "duration_now": round(total_new, 3),
                 "words_per_second": round(nwords / (nw[-1]['end'] - nw[0]['start']), 2)})
json.dump(P, open(SRC + '-paced-words.json', 'w'), indent=1, ensure_ascii=False)
print('edits', len(edits), 'duration', round(total_old, 2), '->', round(total_new, 2), 'w/s', P['pacing']['words_per_second'],
      'was', round(nwords / (W[-1]['end'] - W[0]['start']), 2))
