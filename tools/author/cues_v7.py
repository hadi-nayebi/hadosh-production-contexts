# Authoring aid (round 19): builds cues.json for the v7 script (plan/script-v7.txt) from ONE continuous take (the v7 take, HQ s-claude-q4-010;
# until it lands, the provisional bridge from the v6 take, tools/author/bridge_v7.py). Same method as cues_v6.py:
# Every line is a span of that take, placed at its own moment in the take (place.at = LEAD + the take's time), so the speaker's
# own pauses and pace stay exactly as spoken: no line is moved, stretched or re-gapped (Hadi, Dec 14: the sped and slowed takes
# sounded unnatural). The acts refer to lines by these ids and to words by @id.word#n, so a new take only changes this file.
# With no take yet (TAKE missing) it writes a PROVISIONAL sheet: word times from a reading model calibrated on the v3 take,
# marked provisional, so the acts can be choreographed now and snap to the real take when it lands (HQ s-claude-q4-007).
# Round 16 (Hadi, Dec 20): v6 keeps every word of the published narration; lines are listed explicitly, one cue per beat
# of plan/BEATS-r16.md (the electron/token sentence is two cues, split at its comma, because the two halves are two beats).
import json, os, re, sys, wave
ROOT = '/home/claude/q4/wt/'
TAKE = sys.argv[1] if len(sys.argv) > 1 else ROOT + 'assets/voice/Quadrillion-v7-take01-words.json'
if not os.path.exists(TAKE): TAKE = ROOT + 'assets/voice/v7-bridge-words.json'   # until the v7 take lands: the v6 take, re-gapped and with the boat lines cut (tools/author/bridge_v7.py)
LEAD = 1.6   # the first token moves 1.6 s before the first word (unchanged from round 3)
LINES = [  # (id, why, text): the v7 script, in order, cut into the film's beats (plan/CHOREOGRAPHY-r19.md, section 6)
 ("hook", "the fact", "Did you know? Three point two quadrillion tokens are processed every month."),
 ("token", "what a token is", "A token is a word, or a piece of one."),
 ("google", "whose count", "And that is Google alone, by Google's own count."),
 ("growth", "how fast it grew", "Its monthly processing grew by more than three hundred times in two years."),
 ("howmuch", "the yardstick: text written by people", "To understand the scale, consider this: the usable public text written by people is estimated at three hundred trillion tokens."),
 ("tenth", "the comparison: a tenth", "That's about a tenth of Google's monthly volume."),
 ("sayagain", "his emphasis beat", "Let me say that again."),
 ("tenfold", "ten times, every month", "Every month, Google alone processes more than ten times the estimated usable public text written by people."),
 ("again", "the same words again and again", "The same words, passing through again and again."),
 ("where", "act 2 opens: every token goes to work", "And here is what it does: every token of it goes to work."),
 ("search", "job 1", "A search comes back as a written answer."),
 ("voice", "jobs 2 and 3", "A voice becomes text; a long document, a summary."),
 ("hours", "job 2, multiplied", "Millions of hours of speech become text."),
 ("billions", "job 1, multiplied", "Billions of searches are answered in written words."),
 ("lang", "job 4", "Words written in one language are read in another."),
 ("onestream", "the jobs are one stream", "One stream does all of this."),
 ("power", "the electron stream", "If the electron stream was a general form of energy,"),
 ("stream", "the token stream", "the token stream is a general form of intelligence."),
 ("humanity", "at this scale", "And so humanity, with its machines, is now processing language at this scale."),
 ("think", "his beat", "Think about it."),
 ("minds", "physical to cognitive power", "If the industrial revolution multiplied humanity's physical power, this could be the start of an era that multiplies humanity's cognitive power."),
 ("begin", "act 3 opens: the 2017 paper", "What set this in motion? The trail leads back to a paper from twenty seventeen: Attention Is All You Need."),
 ("hope", "the holy grail", "By then, building AI models that could understand and translate language had long been a holy grail."),
 ("predict", "the way in", "And learning to predict the next word offered a way into the patterns of language."),
 ("team", "the idea: attention", "So a team at Google built a new architecture around attention."),
 ("lookback", "what attention does", "It could learn which earlier words mattered, and pay more attention to them when predicting the next word."),
 ("named", "the Transformer was born, the T in ChatGPT", "The Transformer was born, the T in ChatGPT: a model of language that could learn from vast collections of text."),
 ("series", "act 4: one ability grew into another", "In this series, we will learn how one ability grew into another: how predicting the next word became agentic systems doing jobs."),
 ("along", "what the viewer gets", "We will trace how it matured from twenty seventeen to today, and build an intuitive understanding of it: how to use it, and how to live through it."),
 ("simple", "the turn to the next film", "And we'll begin with a simple question:"),
 ("question", "the next film's question", "how could a computer turn a word into numbers, and still keep its meaning?")]
IDS = [(a, b) for a, b, c in LINES]
lines_txt = [c for a, b, c in LINES]
def toks(s): return re.findall(r"[A-Za-z0-9'’]+(?:\.\.\.)?", s)
words_by_line = [toks(g) for g in lines_txt]
_script = ' '.join(l.strip() for l in open(ROOT + 'plan/script-v7.txt') if l.strip() and l.strip() != '[break]')
assert toks(' '.join(lines_txt)) == toks(_script), 'cue lines do not match plan/script-v7.txt'
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower().replace('’', "'"))
PAUSE_AFTER = {}  # pause after a line (provisional only), per HQ s-claude-q4-007
for k in ['again', 'minds', 'named']: PAUSE_AFTER[k] = 0.8      # [break]
PAUSE_AFTER['sayagain'] = 0.5; PAUSE_AFTER['think'] = 0.5   # the held beats asked for in HQ s-claude-q4-007
PAUSE_AFTER['power'] = -0.5 + 0.32; PAUSE_AFTER['simple'] = 0.5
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
    clip = 'assets/voice/' + take['audio']; prov = bool(take.get('provisional')); dur = take['duration']
    if prov and not os.path.exists(ROOT + clip):   # round 19: the v7 bridge carries real voice; only a missing clip is written as silence
        w = wave.open(ROOT + clip, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(b'\0\0'*int(48000*dur)); w.close()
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
    dur = t; clip = 'assets/voice/v6-provisional-silence.wav'
    w = wave.open(ROOT + clip, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(b'\0\0'*int(48000*dur)); w.close()
lines = []
for k, (lid, why, text, got) in enumerate(out):
    nxt = out[k+1][3][0]['s'] if k + 1 < len(out) else got[-1]['e'] + 1.0
    a = max(0.0, got[0]['s'] - 0.12); b = min(nxt - 0.05, got[-1]['e'] + 0.35)
    lines.append({"id": lid, "text": text, "why": why, "clip": clip, "span": [round(a, 3), round(b, 3)], "source": "take",
                  "place": {"at": round(LEAD + got[0]['s'], 3), "why": "where it falls in the continuous take (+%.1f s lead): the speaker's own pause, unchanged" % LEAD},
                  "words": got})
C = {"about": ("The cue sheet (v7): one continuous take in Hadi's cloned voice, cut into lines only so the film can refer to them. "
               "Each line plays its span of the take at the take's own time, so pace and pauses are exactly as spoken. Built by tools/author/cues_v7.py."
               + (" PROVISIONAL: the v7 take requested in HQ s-claude-q4-010 has not landed; this is the v6 take re-gapped with the boat lines cut "
                  "(tools/author/bridge_v7.py), so the acts can be choreographed now. The real take replaces only this file." if prov else "")),
     "provisional": prov, "take_duration": round(dur, 3),
     "transcript": {"published_words": 345, "v7_words": sum(len(o[3]) for o in out),
                    "why": "v7 keeps every word of the published narration in order, adds transitions, and cuts the boat example (plan/TRANSCRIPT-r19.md)"},
     "pacing": (take or {}).get("pacing"),
     "lines": lines}
json.dump(C, open(ROOT + 'cues.json', 'w'), indent=1, ensure_ascii=False)
print('lines', len(lines), 'words', C['transcript']['v7_words'], 'take', round(dur, 2), 's', 'provisional' if prov else 'REAL', 'film end of speech', round(LEAD + out[-1][3][-1]['e'], 2))
