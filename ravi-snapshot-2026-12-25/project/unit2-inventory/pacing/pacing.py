"""U2-PACING-DENSITY: measure visual density vs narration, Unit 1 (approved) vs Unit 2 (shipped v1/FINAL).
Sources (read-only):
  words  : work/cut16/Guide/Words.csv (locked transcript wording, local frames per unit)
  pixels : unit1-final/Unit-01-Ravi-FINAL.mp4, unit2-final/Unit-02-FINAL.mp4 (frame diffs, work/*-dmean.npy)
  curves : U1 = unit1-build/spec/anim.json (FINAL timeline) + unit1-inventory/anim.json (Cut 13 Atelier, remapped by
           unit1-ravi-v5 W()); U2 = unit2-ravi-v1/work/anim.json (Cut 13 Picture-02, remapped by apply_u2v1 PAUSES)
           with v1 changes C1-C6/C11 overlaid from unit2-ravi-v1/changes-log.md.
Run: python3 pacing.py  -> pacing.json + prints summary. Self-test: python3 pacing.py --selftest
"""
import csv, json, re, os, sys
import numpy as np
P = os.path.expanduser('~/workspace/projects/section-zero-blender')
OUT = os.path.join(P, 'unit2-inventory/pacing')
FPS = 30
STILL_T = 0.02     # mean abs frame diff (0-255, 160x90 gray) at or below = no visible change
CLEAR_T = 0.08     # clearly visible change
WIN = 15           # emphasis window +-0.5 s

def words(unit):
    rows = [r for r in csv.DictReader(open(os.path.join(P, 'work/cut16/Guide/Words.csv'), encoding='utf-8-sig')) if r['Unit'] == str(unit)]
    return [dict(beat=r['Cue'], w=r['Word'], f=int(r['Local frame'])) for r in rows]

# ---------- time maps
def W1(x):  # unit1-ravi-v5/scripts/word_alignment.py (Cut 13 Atelier -> FINAL)
    C3, S4A, S4B, C6, C8 = 492, 518, 597, 776, 1212
    y = x
    if x > C3: y += 13
    if x > S4A: y += 13 * min(1.0, (x - S4A) / (S4B - S4A))
    if x > C6: y += 27
    if x > C8: y += 13
    return round(y)
PAUSES2 = [(575, 13), (775, 16), (1020, 16), (1355, -70), (1900, -9), (2182, 15), (2445, -5), (2700, -10)]
def W2(f):  # apply_u2v1.remap (Cut 13 -> v1); frames inside a deleted span collapse to the cut point
    g = f
    for p, d in sorted(PAUSES2):
        if f > p:
            if d < 0 and f <= p - d: return p + 1 + sum(dd for pp, dd in PAUSES2 if pp < p)
            g += d
    return g

def base(n):
    n = re.sub(r'^Clear plate \| ', '', n)
    return re.sub(r'\.\d{3}$', '', n)

def kind(path, vfirst, vlast, vmin, vmax):
    if path == 'location' or path.startswith('rotation'): return 'move'
    if path == 'scale':
        if vmin < 0.05 and vfirst < 0.05 < vlast: return 'enter'
        if vmin < 0.05 and vlast < 0.05 < vfirst: return 'exit'
        if vmin < 0.05: return 'enter/exit'
        return 'emphasis'
    if path in ('color', 'hide_render'): return 'fade'
    return 'emphasis'

def events_from_dump(path, remap, skip_owners=()):
    d = json.load(open(path)); ev = []
    for fc in d['fcurves']:
        if fc['path'] == 'hide_viewport': continue
        objs = fc.get('objects') or [fc['owner']]
        if all(o.startswith('Clear plate') for o in objs): continue   # duplicate of the real object (dissolve plate)
        lab = base(objs[0]) if fc['kind'] == 'object' else base(fc['owner'])
        if lab in skip_owners: continue
        if 'Camera' in lab: k = 'camera'
        else: k = kind(fc['path'], fc['v_first'], fc['v_last'], fc['vmin'], fc['vmax'])
        for a, b in fc['intervals']:
            ev.append(dict(label=lab, kind=k, a=remap(a), b=remap(b), src=os.path.relpath(path, P)))
    return ev

def events_from_spec(path):
    d = json.load(open(path)); ev = []; owners = set()
    for ch in d['channels']:
        ks = ch.get('keys') or []
        if len(ks) < 2: continue
        lab = base(ch['owner']); owners.add(ch['owner'])
        vals = [k['co'][1] for k in ks]; fr = [k['co'][0] for k in ks]
        k = 'camera' if 'Camera' in lab else kind(ch['path'], vals[0], vals[-1], min(vals), max(vals))
        a = None
        for i in range(1, len(ks)):
            moving = abs(vals[i] - vals[i - 1]) > 1e-6 or abs(ks[i - 1]['hr'][1] - vals[i - 1]) > 1e-6 or abs(ks[i]['hl'][1] - vals[i]) > 1e-6
            if moving and a is None: a = fr[i - 1]
            if not moving and a is not None:
                ev.append(dict(label=lab, kind=k, a=int(a), b=int(fr[i - 1]), src='unit1-build/spec/anim.json')); a = None
        if a is not None: ev.append(dict(label=lab, kind=k, a=int(a), b=int(fr[-1]), src='unit1-build/spec/anim.json'))
    return ev, owners

def merge(ev):
    ev = sorted(ev, key=lambda e: (e['label'], e['a']))
    out = []
    for e in ev:
        # same thing, gap <= 8 f: one gesture (a glow pulse rises, holds, falls: Unit 2 keys rise and fall separately)
        if out and out[-1]['label'] == e['label'] and e['a'] <= out[-1]['b'] + 8:
            o = out[-1]; o['b'] = max(o['b'], e['b'])
            if e['kind'] not in o['kind'].split('+'): o['kind'] += '+' + e['kind']
        else: out.append(dict(e))
    return sorted(out, key=lambda e: e['a'])

def onsets(ev, gap=6):
    s = sorted(e['a'] for e in ev); cl = []
    for f in s:
        if cl and f - cl[-1][-1] < gap: cl[-1].append(f)
        else: cl.append([f])
    return [c[0] for c in cl]

def runs(mask):
    out = []; start = None
    for i, m in enumerate(list(mask) + [False]):
        if m and start is None: start = i
        if not m and start is not None: out.append((start, i - 1)); start = None
    return out

def concurrency(ev, n):
    """Distinct simultaneous motions. Parts of one prop move on the same interval, so a motion is a
    (start, end) pair rounded to 3 frames; a viewer reads those parts as one movement."""
    c = np.zeros(n + 2, int)
    labs = [set() for _ in range(n + 2)]
    for e in ev:
        if e['kind'] == 'camera': continue
        mid = (round(e['a'] / 3), round(e['b'] / 3))
        for f in range(max(1, e['a']), min(n, e['b']) + 1): labs[f].add(mid)
    return np.array([len(l) for l in labs])

KEYS = {
 1: {'words': ['word', 'numbers', 'number', 'language', 'model', 'English', 'computer', 'idea', 'move', 'Google', 'picture', 'tools'],
     'match': {'word': ['Words', 'English'], 'words': ['Words', 'English'], 'numbers': ['Numbers', 'First numbers'], 'number': ['Numbers'],
               'language': ['LLM', 'back bench'], 'model': ['LLM', 'back bench'], 'English': ['English', 'leaf'], 'computer': ['CRT', 'LLM', 'phosphor'],
               'idea': ['A single idea', 'Pencil', 'Prompt'], 'move': ['next step', 'Two possibilities', 'Direction'],
               'Google': ['Google'], 'picture': ['Tray', 'hinge'], 'tools': ['Tray']}},
 2: {'words': ['canoe', 'yacht', 'galleon', 'two', 'four', 'eight', 'list', 'tag', 'twice', 'labels', 'order', 'size', 'larger', 'era', 'left', 'right', 'smaller', 'map'],
     'match': {'canoe': ['canoe'], 'yacht': ['yacht', 'Counter 4 to yacht'], 'galleon': ['galleon'], 'two': ['2', 'Number row'], 'four': ['4', 'four', 'Four'],
               'eight': ['8', 'eight'], 'list': ['lookup', 'Number row', 'register'], 'tag': ['Name tag', 'tag'], 'twice': ['Twice', 'Folding rule', '4 to 8'],
               'labels': ['Trade', 'Card', 'plaque'], 'order': ['Ordinal', 'Order', 'Size'], 'size': ['Size', 'size', 'Qualitative'], 'larger': ['larger', 'Growing'],
               'era': ['Era', 'era', 'Compass', 'ticket'], 'left': ['Era', 'galleon', 'Move'], 'right': ['Era', 'galleon', 'Right', 'Move'], 'smaller': ['size', 'Size', 'Qualitative'],
               'map': ['map', 'Map', 'register']}},
}

LAND = 31   # Unit 1 grammar: a flight starts ~16 f before the word and LANDS on it; accept onset in [-31, +15] f

def emphasis(unit, wl, ev, dm):
    res = []
    keys = KEYS[unit]
    last_ok = {}
    for i, w in enumerate(wl):
        t = re.sub(r"[^A-Za-z']", '', w['w']).replace("'s", '')
        tl = t.lower()
        key = next((k for k in keys['words'] if k.lower() == tl or (k.lower() + 's') == tl), None)
        if not key: continue
        nxt = re.sub(r"[^a-z]", '', wl[i + 1]['w'].lower()) if i + 1 < len(wl) else ''
        if key in ('two', 'one') and nxt in ('labels', 'numbers', 'possibilities', 'property', 'more', 'number'): continue  # count word, not the number
        toks = keys['match'][key]
        cand = [e for e in ev if e['kind'] != 'camera' and any(tk.lower() in e['label'].lower() for tk in toks)]
        best = None
        for e in cand:
            off = e['a'] - w['f']
            active_emph = ('emphasis' in e['kind']) and e['a'] <= w['f'] <= e['b']
            if -LAND <= off <= WIN or active_emph:
                if best is None or abs(off) < abs(best[0]): best = (off, e)
        near = sorted({e['label'] for e in ev if e['kind'] != 'camera' and -LAND <= e['a'] - w['f'] <= WIN})
        lo, hi = max(0, w['f'] - 1 - WIN), min(len(dm), w['f'] - 1 + WIN)
        px = float(dm[lo:hi].max()) if hi > lo else 0.0
        since = round((w['f'] - last_ok[key]) / FPS, 2) if key in last_ok else None
        status = 'on_time' if best else ('generic_motion' if near else 'none')
        if best: last_ok[key] = w['f']
        res.append(dict(beat=w['beat'], word=w['w'], key=key, frame=w['f'], t=round((w['f'] - 1) / FPS, 2),
                        status=status, matched=(best[1]['label'] if best else None),
                        onset_offset_f=(best[0] if best else None), nearby=near[:8],
                        s_since_same_thing_emphasised=since, pixel_change_in_window=round(px, 3)))
    return res

def analyse(unit, n, ev, dm, wl):
    # a 1-frame change is a visibility toggle at the end of an exit (object already at scale 0): not a visible motion
    ev = merge([e for e in ev if e['b'] >= 1 and e['a'] <= n and e['b'] - e['a'] >= 2])
    on = onsets([e for e in ev if e['kind'] != 'camera'])
    moving = dm > STILL_T
    still = [(a + 2, b + 2) for a, b in runs(~moving)]   # dm[i] = change between frame i+1 and i+2
    conc = concurrency(ev, n)
    beats = []
    bstarts = []
    for w in wl:
        if not bstarts or bstarts[-1][0] != w['beat']: bstarts.append((w['beat'], w['f']))
    for i, (b, f0) in enumerate(bstarts):
        f1 = bstarts[i + 1][1] - 1 if i + 1 < len(bstarts) else n
        if i == 0: f0s = 1
        else: f0s = f0
        span = f1 - f0s + 1
        bev = [e for e in ev if f0s <= e['a'] <= f1]
        bon = [o for o in on if f0s <= o <= f1]
        seg = moving[f0s - 1:f1 - 1]
        st = [r for r in runs(~seg)]
        longest = max([r[1] - r[0] + 1 for r in st], default=0)
        bw = [w for w in wl if w['beat'] == b]
        beats.append(dict(beat=b, first=f0s, last=f1, seconds=round(span / FPS, 2),
                          text=' '.join(w['w'] for w in bw),
                          events=[dict(label=e['label'], kind=e['kind'], a=e['a'], b=e['b']) for e in bev],
                          n_events=len(bev), onsets=len(bon), onsets_per_10s=round(len(bon) / span * FPS * 10, 2),
                          moving_share=round(float(seg.mean()) if len(seg) else 0, 3),
                          longest_still_s=round(longest / FPS, 2),
                          max_concurrent=int(conc[f0s:f1 + 1].max()) if f1 >= f0s else 0,
                          frames_ge3_concurrent=int((conc[f0s:f1 + 1] >= 3).sum())))
    # long stills with the words spoken inside
    stills = []
    for a, b in still:
        L = b - a + 1
        if L < 30: continue
        inside = [w for w in wl if a <= w['f'] <= b]
        stills.append(dict(first=a, last=b, seconds=round(L / FPS, 2), t0=round((a - 1) / FPS, 2),
                           words=' '.join(w['w'] for w in inside), n_words=len(inside)))
    busy = [(a, b) for a, b in runs(conc[1:n + 1] >= 3)]
    busy = [dict(first=a + 1, last=b + 1, seconds=round((b - a + 1) / FPS, 2), max_concurrent=int(conc[a + 1:b + 2].max()),
                 labels=sorted({e['label'] for e in ev if e['kind'] != 'camera' and e['a'] <= b + 1 and e['b'] >= a + 1}),
                 words=' '.join(w['w'] for w in wl if a + 1 <= w['f'] <= b + 1)) for a, b in busy]
    emp = emphasis(unit, wl, ev, dm)
    return dict(unit=unit, frames=n, seconds=round(n / FPS, 2), n_events=len(ev), n_onsets=len(on),
                onsets_per_10s=round(len(on) / n * FPS * 10, 2),
                moving_share=round(float(moving.mean()), 3), clear_share=round(float((dm > CLEAR_T).mean()), 3),
                longest_still_s=max([s['seconds'] for s in stills], default=0),
                longest_still_speaking_s=max([s['seconds'] for s in stills if s['n_words'] > 0], default=0),
                max_concurrent=int(conc.max()), frames_ge3_concurrent=int((conc >= 3).sum()),
                longest_ge3_s=max([b['seconds'] for b in busy], default=0),
                emphasis_on_time=sum(e['status'] == 'on_time' for e in emp), emphasis_generic=sum(e['status'] == 'generic_motion' for e in emp), emphasis_none=sum(e['status'] == 'none' for e in emp),
                emphasis_total=len(emp),
                beats=beats, stills=stills, busy=busy, emphasis=emp, onset_frames=on,
                events=[dict(label=e['label'], kind=e['kind'], a=e['a'], b=e['b'], src=e['src']) for e in ev])

CARD_PARTS = ('ID | ', 'B013 | Card', 'Rank | ', 'Canoe | ', 'Yacht | ', 'Galleon | ', 'Clay | ', 'Ink | canoe', 'Ink | yacht',
              'Ink | galleon', 'Face | ', 'Ivory glaze | ')
ERA_PARTS = ('B017 | Era ticket', 'Era | deckled edge', 'Ink | c. 1600', 'Clip | brass')
def unit2_v1(ev):
    """Apply the v1 changes from unit2-ravi-v1/changes-log.md (v1 frames) to the remapped Cut 13 events:
    C1-C3 cards now fly (16 f arc) and land with Unit 1 bounces (C9 contact windows), replacing the Cut 13 slide+fade-in;
    C4 era ticket flies 1751-1786 (was faded in 40 f early); C5/C6 counter hops; C11 fades became 14 f shrinks."""
    win = [(41, 145), (716, 835), (1516, 1577)]
    keep = []
    for e in ev:
        if any(lo <= e['a'] <= hi for lo, hi in win) and e['label'].startswith(CARD_PARTS) and e['kind'] != 'exit' \
                and not ('B013 | Card' in e['label'] and e['a'] >= 841): continue
        if 1700 <= e['a'] <= 1760 and e['label'].startswith(ERA_PARTS): continue
        if e['label'] == 'B010 | Carry the four' and (180 <= e['a'] <= 196 or 300 <= e['a'] <= 357): continue
        keep.append(e)
    land = {'ID card canoe': 57, 'ID card yacht': 92, 'ID card galleon': 126, 'Trade card galleon': 737, 'Trade card yacht': 767,
            'Trade card canoe': 822, 'Size card canoe': 1533, 'Size card yacht': 1555, 'Size card galleon': 1577, 'Era ticket c. 1600': 1767}
    for lab, f in land.items():
        # one continuous motion: 16 f arc then the Unit 1 bounces (contacts +0,+9,+15,+19), as Unit 1's own curves read
        keep.append(dict(label=lab + ' (flight + bounces)', kind='enter+move', a=f - 16, b=f + 19, src='changes-log C1-C4, C9'))
    keep += [dict(label='Counter 4 hop + tap-bounce (C5)', kind='enter+move', a=180, b=217, src='changes-log C5'),
             dict(label='Counter 4 to yacht label (C6)', kind='move', a=341, b=357, src='changes-log C6')]
    for lab, a_, b_ in [('X1 ID cards/counter/name tag shrink', 430, 444), ('X2 trade card canoe shrink', 1088, 1102),
                        ('X3 trade cards + anything plaque shrink', 1282, 1296), ('X4 folding rule + 4 to 8 shrink', 1419, 1433),
                        ('X5 arrow right means larger shrink', 1681, 1695), ('X6 recall tag shrink', 2248, 2262),
                        ('X7 qualitative size guide shrink', 2442, 2456)]:
        keep.append(dict(label=lab, kind='exit', a=a_, b=b_, src='changes-log C11'))
    return keep

def main():
    w1, w2 = words(1), words(2)
    s_ev, s_owners = events_from_spec(os.path.join(P, 'unit1-build/spec/anim.json'))
    old = events_from_dump(os.path.join(P, 'unit1-inventory/anim.json'), W1, skip_owners={base(o) for o in s_owners})
    ev1 = s_ev + old
    dm1 = np.load(os.path.join(OUT, 'work/u1-dmean.npy')); dm2 = np.load(os.path.join(OUT, 'work/u2-dmean.npy'))
    ev2 = events_from_dump(os.path.join(P, 'unit2-ravi-v1/work/anim.json'), W2)
    # drop Cut 13 fades that v1 replaced by shrinks (their alpha/hide events), keep everything else
    repl = [(419, 455), (1037, 1063), (1228, 1260), (1434, 1469), (1704, 1721), (2269, 2281), (2464, 2481)]
    rv1 = [(W2(a), W2(b)) for a, b in repl]
    ev2 = unit2_v1([e for e in ev2 if not (e['kind'] in ('fade', 'move+exit', 'exit', 'enter/exit') and any(abs(e['a'] - a) <= 2 for a, b in rv1))])
    u1 = analyse(1, 1356, ev1, dm1, w1); u2 = analyse(2, 2748, ev2, dm2, w2)
    out = dict(job='U2-PACING-DENSITY', thresholds=dict(still=STILL_T, clear=CLEAR_T, emphasis_window_f=WIN, land_window_f=LAND), unit1=u1, unit2=u2)
    pj = os.path.join(OUT, 'pacing.json')
    if os.path.exists(pj):   # keep the reviewer's verdicts across reruns
        old = json.load(open(pj))
        for k in ('unit1_range', 'flags', 'emphasis_judged'):
            if k in old: out[k] = old[k]
    json.dump(out, open(pj, 'w'), indent=1)
    for u in (u1, u2):
        print({k: v for k, v in u.items() if not isinstance(v, list)})
    return u1, u2

def selftest():
    # still detection / busy detection must catch known cases
    dm = np.zeros(300); dm[50:100] = 1.0
    st = runs(~(dm > STILL_T)); assert st[0] == (0, 49) and st[1] == (100, 299), st
    ev = [dict(label=l, kind='move', a=10 + 4 * i, b=40 + 4 * i) for i, l in enumerate('abc')] + [dict(label='e', kind='move', a=10, b=40), dict(label='d', kind='camera', a=0, b=300)]
    c = concurrency(ev, 300); assert c[20] == 3 and c[5] == 0 and c[50] == 0, (c[20], c[5])  # 'e' shares a's interval: same motion
    assert W2(575) == 575 and W2(576) == 589 and W2(1356) == W2(1355) + 1 and W2(2782) == 2748, (W2(576), W2(2782))
    assert W1(1290) == 1356, W1(1290)
    wl = [dict(beat='B1', w='canoe', f=100)]
    e_ok = [dict(label='ID | print canoe', kind='enter', a=95, b=110)]
    e_bad = [dict(label='ID | print canoe', kind='enter', a=200, b=210)]
    assert emphasis(2, wl, e_ok, np.zeros(300))[0]['status'] == 'on_time' and emphasis(2, wl, e_bad, np.zeros(300))[0]['status'] == 'none'
    e_land = [dict(label='ID | print canoe', kind='enter+move', a=84, b=110)]  # starts 16 f early, lands on the word
    assert emphasis(2, wl, e_land, np.zeros(300))[0]['status'] == 'on_time'
    print('SELFTEST pacing PASS 5/5')

if __name__ == '__main__':
    selftest()
    if '--selftest' not in sys.argv: main()
