"""U6-GEN-INPUTS findings: the measurements behind the must-fix list (README). Plain Python, read-only.
Inputs: scene-keys.json (u6_scene_dump.py on v5g-baked), inventory.json (inventory.py), the v5b voice
track unit6-ravi-v2/music/qa/u6-voice-moved.wav (u6-v5-mix voice, bit-identical narration), words-u6.json.
Run (cwd PROJ): render-slot/cpulock --job U6-GEN-INPUTS -- nice -n 15 \
   ~/workspace/tools/audioenv/bin/python3 work/u6-gen-inputs/findings.py   -> findings.log, findings.json
"""
import json, os, sys, re
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
KEYS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'scene-keys.json')
INV = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'inventory.json')
VOICE = sys.argv[3] if len(sys.argv) > 3 else os.path.join(PROJ, 'unit6-ravi-v2/music/qa/u6-voice-moved.wav')
WORDS = os.path.join(PROJ, 'origin-grid/timing/words-u6.json')
src = open(os.path.join(HERE, 'inventory.py')).read().split("rows, grid = [], []")[0]
sys.argv = [sys.argv[0], KEYS]
exec(src)  # gives d, OBJ, own_mask, drawn_mask, frames, F0, F1, words, refuse (and an OUT we must not use)
OUT = os.path.join(HERE, 'findings.json')  # set AFTER exec: inventory's OUT would overwrite inventory.json
if os.path.abspath(OUT) == os.path.abspath(INV):
    refuse('findings would overwrite the inventory')
inv = json.load(open(INV))
if inv['census']['reference_sha256'] != REF_SHA:
    refuse('inventory not from the reference')
R = {}

# ---- 1. voice gaps (silence between takes), measured on the voice track itself
v, sr = sf.read(VOICE, dtype='float64')
if v.ndim > 1:
    v = v.mean(1)
if abs(len(v) / sr * 30 - F1) > 0.5:
    refuse('voice length %.2f f != %d' % (len(v) / sr * 30, F1))
spf = sr // 30; n = len(v) // spf
db = 20 * np.log10(np.sqrt((v[:n * spf].reshape(n, spf) ** 2).mean(1) + 1e-20))
TH = -50.0
quiet = db < TH
# Researched bounds (Hadi Dec 24 12:40; Unit 5 reviewed retime): sentence floor 0.70 s,
# idea/section ceiling 1.50 s (a long sentence gap is an idea pause; the floor that
# applies at every sentence boundary is the sentence floor), rhetorical question
# ~1.6 s (floor 1.45, ceiling 1.65 as before), mid-sentence floor n/a.
BOUNDS = {'question': (1.45, 1.65), 'sentence': (0.70, 1.5), 'mid-sentence': (None, 1.5)}


def gap_row(f0, f1, pw, nw):
    length = max(0, f1 - f0 + 1)
    s = length / 30.0
    kind = ('question' if pw and pw.endswith('?') else
            'sentence' if pw and pw[-1:] in '.!' else 'mid-sentence')
    floor, ceiling = BOUNDS[kind]
    return dict(silent_frames=[f0, f1], seconds=round(s, 2), after=pw, before=nw, kind=kind,
                floor_s=floor, ceiling_s=ceiling,
                under=bool(floor is not None and s < floor - 1e-9), over=s > ceiling + 1e-9,
                insert_to_floor_frames=(max(0, int(round(floor * 30)) - length) if floor else 0),
                cut_to_ceiling_frames=max(0, length - int(round(ceiling * 30))))


gaps = []
i = 0
while i < n:
    if quiet[i]:
        j = i
        while j < n and quiet[j]:
            j += 1
        if (j - i) >= 9 and i > 0 and j < n:  # 9 f minimum, as Unit 5 (12 hid an 11 f sentence gap)
            f0, f1 = i + 1, j  # silent frames f0..f1 (1-based)
            prev = [w for w in words if w['f0'] <= f0]
            nxt = [w for w in words if w['f0'] >= f1 - 3]
            gaps.append(gap_row(f0, f1, prev[-1]['w'] if prev else None, nxt[0]['w'] if nxt else None))
        i = j
    else:
        i += 1
# Zero/short-pause sentence boundaries never form a >=9 f silence: sweep every
# sentence/question word boundary and list any not already measured above.
for a, b in zip(words, words[1:]):
    if a['w'][-1:] not in '.?!':
        continue
    if any(g['after'] == a['w'] and a['f1'] - 15 <= g['silent_frames'][0] <= b['f0'] + 3 for g in gaps):
        continue
    run = [f for f in range(a['f1'], b['f0'] + 1) if 1 <= f <= n and quiet[f - 1]]
    if run:
        gaps.append(gap_row(run[0], run[-1], a['w'], b['w']))
    else:  # no pause at all: empty silence just before the next word
        gaps.append(gap_row(b['f0'], b['f0'] - 1, a['w'], b['w']))
gaps.sort(key=lambda g: g['silent_frames'][0])
R['voice_gaps'] = dict(threshold_db=TH, min_frames=9, bounds=BOUNDS, gaps=gaps,
                       over=[g for g in gaps if g['over']], under=[g for g in gaps if g['under']])

# ---- 2. leaders: count word labels and boat shapes on screen over each leader's life
labels = [o for o in d['objects'] if o['type'] == 'FONT' and 'Origin grid' not in o['colls']
          and not o['name'].startswith('Drum')]  # drum engraved axis words are not word labels for boats
shape_re = re.compile(r'^(?!Home)[A-Za-z]+ \| (detail|gold|line|rim)$')
shapes = [o for o in d['objects'] if shape_re.match(o['name'])]
masks = {o['name']: drawn_mask(o) for o in labels + shapes}
LEADERS = ['ID houseboat • leader', 'ID cutter • leader', 'Trace houseboat', 'Trace cutter', 'Voyage pointer',
           'To mean', 'Houseboat tip', 'Outside hull', 'Long label']
lead = []
for ln in LEADERS:
    if ln not in OBJ:
        refuse('leader %s missing' % ln)
    m = drawn_mask(OBJ[ln])
    on = [k for k, x in enumerate(m) if x]
    if not on:
        lead.append(dict(name=ln, drawn=None)); continue
    wl = [sum(masks[o['name']][k] for o in labels) for k in on]
    shp = set()
    for k in on:
        for o in shapes:
            if masks[o['name']][k]:
                shp.add(o['name'].split(' | ')[0])
    lead.append(dict(name=ln, first=on[0] + 1, last=on[-1] + 1, word_labels_min=min(wl), word_labels_max=max(wl),
                     boat_shapes=sorted(shp),
                     verdict=('REMOVE: few labels (<=%d) -> label sits at its target instead' % max(wl))
                     if max(wl) <= 8 else 'keep: many word labels (Unit 3 kept threads at 9-13)'))
R['leaders'] = lead

# ---- 3. pops: a drawn object vanishing/appearing in one frame at >=30% alpha and >=50% of its size
pops = []
for o in d['objects']:
    if 'Origin grid' in o['colls'] or o['type'] == 'CAMERA' or o['name'].startswith('Arrow base'):
        continue
    m, al, sx, sz = own_mask(o)
    size = [abs(x) * abs(z) for x, z in zip(sx, sz)]
    on = [s for s, k in zip(size, m) if k]
    if not on:
        continue
    smax = max(on)
    for k in range(1, len(m)):
        if m[k - 1] and not m[k] and al[k - 1] >= 0.3 and size[k - 1] >= 0.5 * smax:
            pops.append(dict(name=o['name'], kind='pop-out', frame=k + 1, alpha_before=round(al[k - 1], 3)))
        if not m[k - 1] and m[k] and al[k] >= 0.3 and size[k] >= 0.5 * smax and k + 1 > 1:
            # parent-gated objects (pins inside a drawn group) are judged with the parent chain below
            pops.append(dict(name=o['name'], kind='pop-in', frame=k + 1, alpha_after=round(al[k], 3)))
# keep only pops visible with the parent chain at the frame before (out) / at the frame (in)
vis = []
for p in pops:
    dm = drawn_mask(OBJ[p['name']])
    k = p['frame'] - 1
    if (p['kind'] == 'pop-out' and dm[k - 1]) or (p['kind'] == 'pop-in' and dm[k]):
        vis.append(p)
R['pops'] = vis

# ---- 4. label entrances (standard: grow from a ~3% dot, ballistic arc, bounces)
ent = []
for r in inv['items']:
    if r['type'] == 'FONT' and r['first'] and r['first'] > 1:
        ent.append(dict(name=r['name'], text=r['text'], first=r['first'], entrance=r['entrance'], exit=r['exit']))
R['label_entrances'] = ent
R['label_entrance_counts'] = {k: sum(1 for e in ent if e['entrance'] == k) for k in sorted({e['entrance'] for e in ent})}

# ---- 5. story order: first frame each element reaches 10% / 50% of its peak alpha vs the word introducing it
INTRO = {  # element -> (narration word that introduces it, its first occurrence frame searched in words-u6)
    'House 03 • shaft': 'house.', 'Home pin 03': 'house.', 'House mean point': 'house.',
    'House': 'house.', 'Home 03 | line': 'cluster.', 'Common origin': 'origin.', 'Boatness': 'boatness',
    'Destination': 'houseboat.', 'Voyage': 'cruise', 'Use 0': 'goods,', 'Use 1': 'sport', 'Use 2': 'patrol.',
    'Use 3': 'aboard.', 'Role houseboat': 'home,', 'Role cutter': 'patrol.', 'ID cutter': 'cutter',
    'Step • original • shaft': 'step', 'Axis 0 0': 'axes?', 'Average glint': 'average.'}
so = []
for el, wd in INTRO.items():
    if el not in OBJ:
        refuse('story element %s missing' % el)
    m, al, sx, sz = own_mask(OBJ[el])
    dm = drawn_mask(OBJ[el])
    eff = [a if k else 0.0 for a, k in zip(al, dm)]
    pk = max(eff) or 1.0
    f10 = next((k + 1 for k, a in enumerate(eff) if a >= 0.1 * pk), None)
    f50 = next((k + 1 for k, a in enumerate(eff) if a >= 0.5 * pk), None)
    wf = next((w['f0'] for w in words if w['w'] == wd and (w['f0'] >= 1000 or el in ('Role houseboat', 'Role cutter', 'ID cutter', 'Axis 0 0'))), None)
    lead_s = round((wf - f10) / 30.0, 2) if (wf and f10) else None
    so.append(dict(element=el, word=wd, word_frame=wf, alpha10=f10, alpha50=f50, early_s=lead_s,
                   flag=bool(lead_s is not None and lead_s > 1.0)))
R['story_order'] = so

# ---- 6. grid presence (baked pieces) and camera/facing construction
gm = [0] * len(frames)
for o in d['objects']:
    if 'Origin grid' not in o['colls']:
        continue
    # not via own_mask: its cache would hold 10,766 x 4 x 2346 floats (OOM-killed 19:2x UTC Dec 26)
    a = next((c for c in o['fcurves'] if (c['path'], c['idx']) == ('color', 3)), None)
    if a is None or o['hide_render'] or min(abs(x) for x in o['scale']) <= S_MIN:
        continue
    al = [ev(a['full'], f) for f in frames]; m = [True] * len(frames)
    GA = 0.02  # hidden grid pieces keep a residual alpha 0.0003-0.006 (measured), visible floor ~0.108
    gm = [a + (1 if (k and x >= GA) else 0) for a, k, x in zip(gm, m, al)]
R['grid'] = dict(alpha_threshold=0.02, pieces=inv['grid']['objects'], drawn_spans=spans([g > 0 for g in gm], F0),
                 max_pieces_drawn=max(gm))
R['construction'] = dict(constraints=inv['census']['constraints'], facing_baked=inv['census']['facing_baked'],
                         dense_baked_items=inv['census']['dense_baked_items'], camera=inv['camera'],
                         libraries=inv['census']['libraries'], materials=inv['census']['materials'])
json.dump(R, open(OUT, 'w'), indent=1)

print('VOICE GAPS (silence <%.0f dBFS, >=9 f, plus every sentence/question boundary):' % TH)
for g in gaps:
    print('  f%4d-%4d %.2fs after %-12s before %-8s %-13s floor %s ceiling %.2f %s' % (
        g['silent_frames'][0], g['silent_frames'][1], g['seconds'], g['after'], g['before'], g['kind'],
        ('%.2f' % g['floor_s']) if g['floor_s'] else 'n/a', g['ceiling_s'],
        'OVER -> cut %d f' % g['cut_to_ceiling_frames'] if g['over'] else
        'UNDER -> insert %d f' % g['insert_to_floor_frames'] if g['under'] else 'ok'))
print('GAPS OVER CEILING', len(R['voice_gaps']['over']), 'total cut', sum(g['cut_to_ceiling_frames'] for g in R['voice_gaps']['over']))
print('GAPS UNDER FLOOR', len(R['voice_gaps']['under']), 'total insert', sum(g['insert_to_floor_frames'] for g in R['voice_gaps']['under']))
print('LEADERS:')
for l in lead:
    print('  ', json.dumps(l))
print('POPS (visible, one-frame):', len(vis))
for p in vis:
    print('  ', json.dumps(p))
print('LABEL ENTRANCES', R['label_entrance_counts'])
for e in ent:
    print('   %-22s %-16s f%-5d %-10s exit %s' % (e['name'], e['text'], e['first'], e['entrance'], e['exit']))
print('STORY ORDER (alpha 10%/50% vs introducing word):')
for s in so:
    print('   %-24s word %-11s f%-5s a10 f%-5s a50 f%-5s early %ss %s' % (s['element'], s['word'], s['word_frame'],
          s['alpha10'], s['alpha50'], s['early_s'], 'FLAG' if s['flag'] else ''))
print('GRID', json.dumps(R['grid']))
print('CONSTRUCTION', json.dumps({k: v for k, v in R['construction'].items() if k != 'camera'}))
print('FINDINGS OK')
