# Authoring aid: builds cues.json for the v4 script (plan/script-v4.txt) from ONE continuous take.
# Every line is a span of that take, placed at its own moment in the take (place.at = LEAD + the take's time), so the speaker's
# own pauses and pace stay exactly as spoken: no line is moved, stretched or re-gapped (Hadi, Dec 14: the sped and slowed takes
# sounded unnatural). The acts refer to lines by these ids and to words by @id.word#n, so a new take only changes this file.
# With no take yet (TAKE missing) it writes a PROVISIONAL sheet: word times from a reading model calibrated on the v3 take
# (2.65 words/s, the pauses asked for in HQ s-claude-q4-005), marked provisional, so the acts can be choreographed now and
# snap to the real take when it lands.
import json, os, re, sys, wave
ROOT = '/home/claude/q4/wt/'
TAKE = sys.argv[1] if len(sys.argv) > 1 else ROOT + 'assets/voice/Quadrillion-v4-take01-paced-words.json'  # take01, re-paced by meaning (tools/author/take_pace_v4.py)
LEAD = 1.6   # the first token moves 1.6 s before the first word (unchanged from round 3)
IDS = [  # (id, why the line is its own cue)
 ("hook", "the fact"), ("token", "what a token is"), ("google", "whose count"), ("growth", "how fast it grew"),
 ("howmuch", "the yardstick: all usable public text"), ("tenfold", "the comparison"), ("again", "the honest caveat: much is repeated"),
 ("where", "act 2 opens: where it goes"), ("search", "job 1"), ("voice", "jobs 2 and 3"), ("lang", "job 4"),
 ("power", "the electricity comparison"), ("stream", "tokens as a general current"), ("minds", "hands to minds"),
 ("begin", "act 3 opens: the 2017 paper"), ("hope", "the old hope"), ("predict", "the way in"), ("team", "the idea: attention"),
 ("lookback", "what attention does"), ("tryit", "the viewer's own guess"), ("dock", "the answer, and why"), ("horse", "change one word"),
 ("tested", "the proof"), ("named", "the name"), ("inside", "it is still inside today's AI"), ("tee", "the T in ChatGPT"),
 ("series", "act 4: where the series goes"), ("along", "what the viewer gets"), ("simple", "the turn to the next film"),
 ("question", "the next film's question")]
txt = open(ROOT + 'plan/script-v4.txt').read().replace('[break]', '')
groups = []  # script sentences merged into the 30 cue lines (want: sentences per line)
want = [2, 1, 1, 1, 2, 1, 1, 2, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1]
def toks(s): return re.findall(r"[A-Za-z0-9'’]+(?:\.\.\.)?", s)
raw = [l.strip() for l in open(ROOT + 'plan/script-v4.txt') if l.strip() and l.strip() != '[break]']
S = []
for l in raw: S += [x for x in re.split(r'(?<=[.?!])\s+', l) if x]
# S now holds sentences; the final two script lines ("And we'll begin..." / "how could...") are separate lines already
assert len(S) == sum(want), (len(S), sum(want), S)
i = 0
for n in want: groups.append(' '.join(S[i:i+n])); i += n
lines_txt = groups
words_by_line = [toks(g) for g in lines_txt]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower().replace('’', "'"))
PAUSE_AFTER = {}  # pause after a line (provisional only), per HQ s-claude-q4-005
for k in ['again', 'minds', 'tee']: PAUSE_AFTER[k] = 1.2      # [break]
PAUSE_AFTER['tryit'] = 1.0; PAUSE_AFTER['simple'] = 0.8
take = None
if os.path.exists(TAKE): take = json.load(open(TAKE))
out = []
if take:
    tw = take['words']; j = 0
    for (lid, why), ws, text in zip(IDS, words_by_line, lines_txt):
        got = []
        for w in ws:
            while j < len(tw) and norm(tw[j]['word']) != norm(w): j += 1
            if j >= len(tw): raise SystemExit('take does not match the script at line %s word %r' % (lid, w))
            got.append({"w": w.strip('.'), "s": round(tw[j]['start'], 3), "e": round(tw[j]['end'], 3)}); j += 1
        out.append((lid, why, text, got))
    clip = 'assets/voice/' + take['audio']; prov = False; dur = take['duration']
else:
    t = 0.04; prov = True
    for (lid, why), ws, text in zip(IDS, words_by_line, lines_txt):
        got = []
        for k, w in enumerate(ws):
            L = len(norm(w)); d = 0.05 + 0.046*L                        # word length model fitted to the v3 take
            got.append({"w": w.strip('.'), "s": round(t, 3), "e": round(t + d, 3)}); t += d + 0.07
            tail = w[-1] if not w.endswith('...') else '.'
            src = text.split(w, 1)[1][:1] if w in text else ''
            if src in ',;:': t += 0.32 if src == ',' else 0.42                    # a comma or colon is a breath
        t += 0.5 + PAUSE_AFTER.get(lid, 0)                                      # sentence gap 0.5 s, plus a break
        out.append((lid, why, text, got))
    dur = t; clip = 'assets/voice/v4-provisional-silence.wav'
    w = wave.open(ROOT + clip, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(b'\0\0'*int(48000*dur)); w.close()
lines = []
for k, (lid, why, text, got) in enumerate(out):
    nxt = out[k+1][3][0]['s'] if k + 1 < len(out) else got[-1]['e'] + 1.0
    a = max(0.0, got[0]['s'] - 0.12); b = min(nxt - 0.05, got[-1]['e'] + 0.35)
    lines.append({"id": lid, "text": text, "why": why, "clip": clip, "span": [round(a, 3), round(b, 3)], "source": "take",
                  "place": {"at": round(LEAD + got[0]['s'], 3), "why": "where it falls in the continuous take (+%.1f s lead): the speaker's own pause, unchanged" % LEAD},
                  "words": got})
C = {"about": ("The cue sheet (v4): one continuous take in Hadi's cloned voice, cut into lines only so the film can refer to them. "
               "Each line plays its span of the take at the take's own time, so pace and pauses are exactly as spoken. Built by tools/author/cues_v4.py."
               + (" PROVISIONAL: the take requested in HQ s-claude-q4-005 has not landed; word times come from a reading model "
                  "calibrated on the v3 take, so the acts can be choreographed now. The real take replaces only this file." if prov else "")),
     "provisional": prov, "take_duration": round(dur, 3),
     "transcript": {"published_words": 336, "v4_words": sum(len(o[3]) for o in out),
                    "why": "v4 softens the script (plan/SOFT.md): it talks with the viewer, explains before it impresses, and ends on the next film's question"},
     "pacing": (take or {}).get("pacing"),
     "lines": lines}
json.dump(C, open(ROOT + 'cues.json', 'w'), indent=1, ensure_ascii=False)
print('lines', len(lines), 'words', C['transcript']['v4_words'], 'take', round(dur, 2), 's', 'provisional' if prov else 'REAL', 'film end of speech', round(LEAD + out[-1][3][-1]['e'], 2))
