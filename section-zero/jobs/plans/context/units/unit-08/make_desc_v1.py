#!/usr/bin/env python3
"""Unit 8 desc_v1.json: per panel the locked spoken words + estimated time + what moves (NEW VISUAL design).
Times are ESTIMATES (no audio exists yet): syllables/5.1 per line (house pace 4.8-5.4), silent B082.4 ~2 s, B082.7 3 s,
0.4 s gap between lines. Unit starts at t=0 (unit clock), not the film clock (film position set by TX-U08-LOCK row 11021)."""
import json, re, os
H = os.path.dirname(os.path.abspath(__file__))
L = open(os.path.join(H, 'TRANSCRIPT_LOCKED.md')).read().split('\n')
rows = {}
for i, l in enumerate(L, 1):
    m = re.match(r'\| (B0[\d.]+) \| (.*?) \| (.*?) \|$', l)
    if m: rows[m.group(1)] = dict(text=m.group(2), vis=m.group(3), line=i)
def syl(t):
    t = t.lower().replace('gpt', 'gee pee tee').replace('chatgpt', 'chat gee pee tee')
    n = 0
    for w in re.findall(r"[a-z']+", t):
        w = re.sub(r"e$", "", w) or w; n += max(1, len(re.findall(r'[aeiouy]+', w)))
    return n
t = 0.0; beats = {}
for b, r in rows.items():
    if r['text'].startswith('(silent'):
        d = 3.0 if b == 'B082.7' else 2.0; beats[b] = dict(r, t0=t, t1=t + d, syl=0); t += d + 0.4
    else:
        s = syl(r['text']); d = s / 5.1; beats[b] = dict(r, t0=round(t, 1), t1=round(t + d, 1), syl=s); t += d + 0.6
pp = json.load(open(os.path.join(H, 'panels_v1.json')))['panels']
MOVES = {
 1: 'From the regrouped concept-space fan (Unit 7 end), dozens of new thin arrows sprout from the common origin in every direction, newest faintest, one after another.',
 2: 'The arrows settle to one length; their ends outline a faint shimmering shell: the hypersphere.',
 3: 'Sphere turns slowly on the right; on the left a tall column of number slots climbs out of view (~12,000 numbers per word); a counter idea, no digits drawn.',
 4: 'Close on the origin: a few axes flash at clean right angles, square ticks at the corners, more axes fading out of sight.',
 5: 'Stems shrink away: from outside only a point remains where each arrow meets the surface; thousands of coloured points on the shell.',
 6: 'One point glows; a single faint path runs inward and fades before the middle, two faint local-map patches along it, then the inside goes dark again (tease only; no origin, no other paths).',
 7: 'Hold, then the camera turns and glides down toward the dotted surface; the curved horizon fills the lower frame.',
 8: 'Low over the surface: in three far-apart places points resolve into small flat local maps, lit like towns at night.',
 9: 'Fly in to one map: two short arrows, tags man and woman; the short white step between their tips lights as it is named.',
 10: 'Rise and glide: far across the sphere a second map (brother → sister) and elsewhere a third (king → queen) light their steps as named; the first map stays visible far away.',
 11: 'The three white steps lift off their maps and slide into a parallel row, dotted trails back to where each came from.',
 12: 'Glide to the boat map and the house map (familiar from Units 5 and 7): the same orange step joins boat → boats and house → houses, parallel.',
 13: 'Silent: the camera rises off the surface; the sphere shrinks below.',
 14: 'A handful of familiar arrows from one origin, scattered every which way, calm; sphere a faint ring behind.',
 15: 'Stillness; a faint ghost of the Unit 5 boat bundle (long nearly parallel arrows) recalls "same way all along".',
 16: 'Silent ~3 s: slow pullback into a higher view; from far the scattered arrows lean together along one long shared beam (surprise reveal).',
 17: 'Hold: the shared beam is tagged English; far out, faint other beams hint at other directions (other languages), never named; unit ends, Unit 9 opens at B083.',
}
out = []
for p in pp:
    b = beats[p['beat']]
    out.append(dict(panel=p['panel'], beat=p['beat'], balloons=p['balloons'], balloon_text=p['balloons'], t0=b['t0'], t1=b['t1'],
                    frame_t=round((b['t0'] + b['t1']) / 2, 1), img=p['img'], visual='new', moves='NEW VISUAL (not yet in film): ' + MOVES[p['panel']],
                    src=f"units/unit-08/TRANSCRIPT_LOCKED.md:{b['line']}", note=''))
import keepouts_v1; keepouts_v1.apply(out, pp)  # row 11313: keepout 17/17, measured from panels_v1
json.dump(dict(version='v1', clock='unit clock, estimated from syllables (no audio yet)', panels=out,
               beats={k: dict(text=v['text'], t0=v['t0'], t1=v['t1'], syl=v['syl'], line=v['line']) for k, v in beats.items()}),
          open(os.path.join(H, 'desc_v1.json'), 'w'), indent=1, ensure_ascii=False)
print('total est', round(t, 1), 's;', len(out), 'panels')
