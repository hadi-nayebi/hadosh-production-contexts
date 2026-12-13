#!/usr/bin/env python3
"""Unit 9 desc_v1.json: per panel the locked spoken words + estimated time + what moves (NEW VISUAL design).
Times are ESTIMATES (no audio yet): syllables/5.1 per line (house band 4.8-5.4) + 0.6 s gaps; silent B085.1 3 s.
B083.1 speech (~4 s) is the carry travel itself (Hadi 02:45). Unit clock starts at 0; film position set by TX-U09-LOCK row 11236."""
import json, re, os
H = os.path.dirname(os.path.abspath(__file__))
L = open(os.path.join(H, 'TRANSCRIPT_LOCKED.md')).read().split('\n')
rows = {}
for i, l in enumerate(L, 1):
    m = re.match(r'\| (B0[\d.]+) \| (.*?) \| (.*?) \| (.*?) \|$', l)
    if m: rows[m.group(1)] = dict(text=m.group(2), vis=m.group(3), line=i)
FOREIGN = {'barco': 2, 'bateau': 2, 'boot': 1, 'fune': 2, 'ghayegh': 2}
def syl(t):
    t = t.lower().replace('2017', 'twenty seventeen'); n = 0
    for w in re.findall(r"[a-z']+", t):
        if w in FOREIGN: n += FOREIGN[w]; continue
        w2 = re.sub(r"e$", "", w) or w; n += max(1, len(re.findall(r'[aeiouy]+', w2)))
    return n
t = 0.0; beats = {}
for b, r in rows.items():
    if r['text'].startswith('(silent'):
        d = 3.0; beats[b] = dict(r, t0=round(t, 1), t1=round(t + d, 1), syl=0); t += d + 0.4
    else:
        s = syl(r['text']); d = s / 5.1; beats[b] = dict(r, t0=round(t, 1), t1=round(t + d, 1), syl=s); t += d + 0.6
pp = json.load(open(os.path.join(H, 'panels_v1.json')))['panels']
MOVES = {
 1: 'Opens where Unit 8 ended (English beam tagged): camera settles in English local space at the beam tip; the yellow boat arrow (the idea we started with) lifts out of its cluster, tag boat, small wireframe boat at its tip.',
 2: 'The carry, first half (~2 s, faster than the Unit 7 house move): the boat arrow slides down the English shared direction toward the one shared origin, dotted trail behind; spoken line fills the travel.',
 3: 'The carry, second half (~2 s): through the shared origin and out along the Spanish (orange) direction toward its local cluster; English and Spanish tags on the two directions.',
 4: 'Lands in Spanish local space: the yellow arrow settles onto the Spanish word arrow and they glow as one; tag barco appears at the shared tip.',
 5: 'Hold: both local spaces (English left, Spanish right) glow on their directions from the shared origin, a soft arc links boat and barco: that trip = translation.',
 6: 'Silent ~3 s pullback: both local clusters fade into single averaged points at their tips; new language directions fade in around the origin (teal, lilac, pink, green), words pop at their tips, beams settle into loose families (picture only, never narrated).',
 7: 'The boat idea lights at each language tip as it is named: bateau (French, teal), Boot (German, lilac), fune (Japanese, pink), ghayegh (Persian, green), with barco and boat already lit; each tip gets a tiny wireframe boat.',
 8: 'Wide reveal: dozens of language directions in families from one origin; the naming line lands on the whole picture.',
 9: 'Sentence pairs stream as strings of beads between language tips (books, laws, websites, subtitles): the training data, no hand-drawn directions.',
 10: 'Every direction wobbles (ghost copies at nearby angles): each streamed pair becomes a thread pulling two directions; one thread cannot fix them.',
 11: 'Millions of threads pull taut: ghosts collapse, each direction becomes one crisp line; because languages lean alike, one pair tightens several directions at once.',
 12: 'A faint chat-bubble outline (how most people met language models) gives way to a calculator outline: a sentence (bead string) is carried from the English tip to the Spanish tip — keep the meaning, change the language.',
 13: 'Brief card: a glowing paper page, Attention Is All You Need · Google · 2017, with the translation arc behind it (the paper was first tested on translation). Card is code-lettered; it leaves within the beat.',
 14: 'New pins and threads are added around the origin, including in directions that are not translation pairs: every relationship pins the directions down further.',
 15: 'Push forward along the English direction to its local cluster; all other languages fade into the dark → next unit opens back in English.',
}
out = []
for p in pp:
    b = beats[p['beat']]
    t0, t1 = b['t0'], b['t1']
    if p['beat'] in ('B083.1', 'B086.3', 'B086.6'):  # beats split over two panels: halves of the beat
        first = p['panel'] in (2, 10, 14); mid = round((t0 + t1) / 2, 1); t0, t1 = (t0, mid) if first else (mid, t1)
    out.append(dict(panel=p['panel'], beat=p['beat'], balloons=p['balloons'], balloon_text=p['balloons'], t0=t0, t1=t1,
                    frame_t=round((t0 + t1) / 2, 1), img=p['img'], visual='new', moves='NEW VISUAL (not yet in film): ' + MOVES[p['panel']],
                    src=f"units/unit-09/TRANSCRIPT_LOCKED.md:{b['line']}", note=''))
import keepouts_v1 as KO; KO.apply(out, pp)
json.dump(dict(version='v1', keepout_method='content boxes balloons must not cover, measured by keepouts_v1.py from panels_v1 lettered balloon placement; 0 overlaps with balloon_boxes', clock='unit clock, estimated from syllables (no audio yet)', panels=out,
               beats={k: dict(text=v['text'], t0=v['t0'], t1=v['t1'], syl=v['syl'], line=v['line']) for k, v in beats.items()}),
          open(os.path.join(H, 'desc_v1.json'), 'w'), indent=1, ensure_ascii=False)
print('total est', round(t, 1), 's;', len(out), 'panels')
for k, v in beats.items(): print(k, v['syl'], v['t0'], v['t1'])
