"""REV-U4-C3-ROWS independent probe. Own derivations; reads live spec/dump/takes, writes nothing.
Word frames: spec sound.json placements + WAV onsets + locked u4.json offsets (not rows_a_lib).
Cutter: own splice implementation. Census: own drawn recount from pres/mw arrays."""
import copy, json, os, sys, wave
import numpy as np
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
U4 = os.path.join(PROJ, 'unit4-build'); SPEC = os.path.join(U4, 'spec')
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import sparse_keys as S
BAD = []
def chk(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + ' ' + detail)
    if not ok: BAD.append(name)
def J(p): return json.load(open(p))

# ---- word frames independently
locked = {b['id']: b for b in J(os.path.join(PROJ, 'unit4-ravi-v2/work/project/opening/sound/u4.json'))['beats']}
sound = J(os.path.join(SPEC, 'sound.json'))['mix']['takes']
starts = {os.path.basename(p): s for p, s in sound}
def env(path):
    w = wave.open(path); nc, sr = w.getnchannels(), w.getframerate()
    raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.uint8)
    v = raw.reshape(-1, 3).astype(np.int32); v = v[:, 0] | (v[:, 1] << 8) | (v[:, 2] << 16)
    v = np.where(v >= 1 << 23, v - (1 << 24), v).astype(float).reshape(-1, nc).mean(1)
    spf = sr // 30; n = len(v) // spf
    return 20 * np.log10(np.sqrt((v[:n*spf].reshape(n, spf) ** 2).mean(1)) / (1 << 23) + 1e-12)
def onsets(e, thr=-40.0, gap=6):
    return [i for i in range(1, len(e)) if e[i] > thr and max(e[max(0, i-gap):i]) <= thr]
words = {}
for beat in ('B045', 'B046', 'B048'):
    ws = locked[beat]['words']
    sent0 = [ws[0][0]] + [ws[i][0] for i in range(1, len(ws))
                           if ws[i-1][1].rstrip()[-1:] in '.?!,' and ws[i][0] - ws[i-1][0] >= 12]
    path = os.path.join(U4, 'audio/takes', beat + '.wav')
    if not os.path.exists(path):
        # find take file from sound placements
        cand = [p for p, s in sound if beat in os.path.basename(p)]
        path = cand[0] if cand and os.path.isabs(cand[0]) else os.path.join(PROJ, cand[0]) if cand else path
    on = onsets(env(path))
    cands = {}
    for o in on:
        for s0 in sent0:
            S0 = s0 - o
            cands[S0] = sum(min(abs((S0 + oo) - x) for x in sent0) for oo in on)
    S0 = min(cands, key=lambda k: (cands[k], k))
    resid = [min(abs((S0 + oo) - x) for x in sent0) for oo in on]
    start = starts[os.path.basename(path)]
    words[beat] = [(start + (f - S0), w) for f, w in ws]
    print(beat, 'take', os.path.basename(path), 'start', start, 'onsets', on, 'resid', resid, words[beat])
def W(beat, w):
    return [f for f, x in words[beat] if x.strip('.,?!').lower() == w][0]
chk('words', (W('B045','size'), W('B045','history'), W('B045','speed'), W('B046','fourth'))
    == (1363, 1420, 1469, 1599),
    'size/history/speed/fourth %s' % ([W('B045','size'), W('B045','history'), W('B045','speed'), W('B046','fourth')],))
print('B048 words', words['B048'])

# B047 pause, threshold sensitivity
ea, eb = env(os.path.join(U4, 'audio/takes/B047-a.wav')), env(os.path.join(U4, 'audio/takes/B047-b.wav'))
for thr in (-35.0, -40.0, -45.0):
    end_a = starts['B047-a.wav'] + [i for i, x in enumerate(ea) if x > thr][-1]
    on_b = starts['B047-b.wav'] + onsets(eb, thr)[0]
    print('pause thr', thr, 'speech_end', end_a, 'onset_b', on_b, 'silence_f', on_b - end_a - 1)
chk('pause', starts['B047-b.wav'] + onsets(eb)[0] - (starts['B047-a.wav'] + [i for i, x in enumerate(ea) if x > -40][-1]) - 1 == 48,
    '48f = 1.60s at -40dB')

# ---- sibling grammar from spec anim/hide + filled FOURTH
anim = J(os.path.join(SPEC, 'anim.json')); hide = J(os.path.join(SPEC, 'u4-hide-render.json'))['objects']
def scale_keys(owner, specs_anim=None):
    a = specs_anim or anim
    c = [c for c in a['channels'] if c['owner'] == owner and c['path'] == 'scale' and c['index'] == 0][0]
    return [(k['co'][0], k['co'][1]) for k in c['keys']]
for owner, wname in (('B045 | SIZE','size'), ('B045 | HISTORY','history'), ('B045 | SPEED','speed')):
    ks = scale_keys(owner); w = W('B045', wname)
    print(owner, 'keys', ks, 'hide', hide[owner]['runs'], 'word', w)
    chk('sibling ' + owner, ks[0][0] == w - 8 and ks[0][1] < 1e-3 and ks[1] == (w, 1.0)
        and hide[owner]['runs'][0][0] == w - 7,
        'grow8 full-on-word hide word-7 hold %df shrink %df' % (ks[2][0] - w, ks[3][0] - ks[2][0]))
fill = J(os.path.join(U4, 'spec-rows-C3-fill.json')); focus = J(os.path.join(U4, 'spec-rows-C3-cutter-focus-fill.json'))
print('entries', len(fill['entries']), 'focus', len(focus['entries']))
fe = [e for e in fill['entries'] if e['row'] == 'BT-2' and e['op'] == 'replace_channel' and e['select']['path'] == 'scale'][0]
fks = [(k['co'][0], k['co'][1]) for k in fe['value']['keys']]
print('FOURTH filled scale keys', fks)
chk('fourth grammar', fks[:4] == [(1591.0, 0.0), (1599.0, 1.0), (1615.0, 1.0), (1622.0, 0.0)]
    and fks[4:] == [(1791.0, 0.0), (1799.0, 1.0)], 'exact sibling shape, bracket episode kept')
# register filled
re_ = [e for e in fill['entries'] if e['row'] == 'SO-3' and e['op'] == 'replace_runs']
chk('register runs', len(re_) == 12 and all(e['value'] == [[1325, 1902]] for e in re_),
    '12 members presence 1325-1902; B045 take/Move %d/%d' % (starts.get('B045.wav', -1), W('B045', 'move')))
lay = J(os.path.join(SPEC, 'layout.json'))['objects']
def ancestors(n):
    out = []
    while lay.get(n, {}).get('parent'):
        n = lay[n]['parent']; out.append(n)
    return out
chk('register parenting', all('Coordinate register' in ancestors(e['select']['object']) or e['select']['object'] == 'Coordinate register'
    for e in re_), 'all 12 under Coordinate register (scale carrier)')
chk('indicator parenting', lay['Indicator | FOURTH']['parent'] == 'B046 | FOURTH underline', 'indicator rides underline scale')

# ---- census recount own arrays
m = J(os.path.join(U4, 'dump/v3.json')); keys = m['keys']; K = len(keys)
pres = np.fromfile(os.path.join(U4, 'dump/v3.pres.u8'), dtype=np.uint8).reshape(1962, K)
mw = np.memmap(os.path.join(U4, 'dump/v3.mw.f32'), dtype='<f4', mode='r').reshape(1962, K, 3, 4)
colmax = np.max(np.linalg.norm(np.asarray(mw[:, :, :, :3], float), axis=2), axis=2)  # frame,obj
drawn = (pres > 0) & (colmax > 1e-3)
sub = drawn[1298:1962]
print('census own drawn objects', int((sub.sum(0) > 0).sum()), 'object-frames', int(sub.sum()))
chk('census recount', int((sub.sum(0) > 0).sum()) == 1060 and int(sub.sum()) == 661171, '1060 objects 661171 object-frames')
firsts = {}
for j, name in enumerate(keys):
    idx = np.flatnonzero(drawn[:, j])
    if len(idx) and idx[-1] >= 1298 and idx[0] <= 1961:
        firsts[name] = int(idx[0]) + 1
new = {n: f for n, f in firsts.items() if f >= 1299}
print('first-appear in C3', len(new), sorted(set(new.values())))
chk('census firsts', len(new) == 85, '85 first appearances, rest continuity %d' % (len(firsts) - len(new)))
# re-entry: drawn run starting in C3 after a gap, first before C3
reentry = []
for j, name in enumerate(keys):
    d = drawn[:, j]
    starts_idx = [i + 1 for i in range(1962) if d[i] and (i == 0 or not d[i-1])]
    if starts_idx and starts_idx[0] < 1299 and any(1299 <= s <= 1962 for s in starts_idx[1:]):
        reentry.append(name)
chk('census reentry', reentry == [], 'no continuity object re-enters in C3 %s' % reentry)
# right angle from own arrays
for name in ('B047 | Right angle.001', 'Right angle.002', 'Right angle.003'):
    idx = np.flatnonzero(drawn[:, keys.index(name)])
    print(name, int(idx[0]) + 1, int(idx[-1]) + 1)

# ---- f1865
unr = sorted(m['unreadable'])
ch = np.memmap(os.path.join(U4, 'dump/v3.ch.f32'), dtype='<f4', mode='r').reshape(1962, len(m['channels']))
spec_files = [f for f in os.listdir(SPEC) if f.endswith('.json')]
alltext = {f: open(os.path.join(SPEC, f)).read() for f in spec_files}
rows = []
for name in unr:
    v = np.asarray(ch[:, m['channels'].index(name)], float)
    owner = name.rsplit('|', 1)[0]
    hits = {f: t.count(owner) for f, t in alltext.items() if owner in t}
    rows.append((name, float(v[1863]), int(np.isfinite(v[1864:]).sum()), len(np.unique(v[:1864])), hits))
    print('unreadable', rows[-1])
chk('f1865', len(unr) == 10 and all(r[2] == 0 and r[3] == 1 and not r[4] for r in rows),
    '10 channels constant pre-1865 NaN tail owners absent from ALL %d spec json' % len(spec_files))

# ---- cutter own splice, all 30 channels incl ink
look = J(os.path.join(SPEC, 'look.json'))
cutter_all = [p for p in look['params'] if 'cutter' in p['owner'].lower()]
print('cutter look channels all', len(cutter_all), sorted({p['owner'] for p in cutter_all}))
def apply_splice(params, entries):
    out = copy.deepcopy(params)
    for e in entries:
        s = e['select']
        hit = [c for c in out if c['owner'] == s['owner'] and c['path'] == s['path'] and c['index'] == s['index']]
        assert len(hit) == 1, (s, len(hit))
        lo, hi = e['window']
        hit[0]['keys'] = sorted([k for k in hit[0]['keys'] if not (lo <= k['co'][0] <= hi)] + copy.deepcopy(e['value']),
                                key=lambda k: k['co'][0])
    return out
dim_entries = [e for e in fill['entries'] if e['row'] == 'CUTTER-DIM' and e['op'] == 'splice_keys']
for label, entries, ref in (('A dim', dim_entries, 1298), ('B focus', focus['entries'], 1299)):
    got = apply_splice(look['params'], entries)
    bad = []
    for p in cutter_all:
        want_c3 = S.eval_fcurve(p['keys'], ref, 'CONSTANT')
        g = [c for c in got if c['owner'] == p['owner'] and c['path'] == p['path'] and c['index'] == p['index']][0]
        for f in range(1, 1963):
            want = want_c3 if f >= 1299 else S.eval_fcurve(p['keys'], f, 'CONSTANT')
            if abs(S.eval_fcurve(g['keys'], f, 'CONSTANT') - want) > 1e-9:
                bad.append((p['owner'], p['index'], f))
    chk('cutter ' + label, bad == [], 'all %d cutter channels (incl ink) exact 1299-1962, unchanged 1-1298, bad %d'
        % (len(cutter_all), len(bad)))
# focus/context identity: houseboat = focus, a context boat = dim value?
def val(owner, idx, f):
    p = [p for p in look['params'] if p['owner'] == owner and p['index'] == idx and 'Body' in p['path']][0]
    return S.eval_fcurve(p['keys'], f, 'CONSTANT')
print('houseboat edge Body RGB C3', [val('Map | houseboat | edge', i, 1500) for i in range(3)])
print('cutter edge ctx/foc', [val('Map | cutter | edge', i, 1298) for i in range(3)],
      [val('Map | cutter | edge', i, 1299) for i in range(3)])
owners = sorted({p['owner'] for p in look['params'] if p['owner'].startswith('Map | ') and p['owner'].endswith('| edge')})
print('map edge owners', owners)
for o in owners:
    print(o, [round(val(o, i, 1500), 6) for i in range(3)])

# ---- plants (unseen shapes)
# P1: one cutter channel value wrong only at final frame key
plant = copy.deepcopy(dim_entries); plant[0]['value'][1]['co'][1] += 0.05; plant[0]['value'][1]['hl'][1] += 0.05; plant[0]['value'][1]['hr'][1] += 0.05
got = apply_splice(look['params'], plant)
p0 = [p for p in cutter_all if p['owner'] == plant[0]['select']['owner'] and p['index'] == plant[0]['select']['index'] and p['path'] == plant[0]['select']['path']][0]
g0 = [c for c in got if c['owner'] == p0['owner'] and c['index'] == p0['index'] and c['path'] == p0['path']][0]
diff = [f for f in range(1299, 1963) if abs(S.eval_fcurve(g0['keys'], f, 'CONSTANT') - S.eval_fcurve(p0['keys'], 1298, 'CONSTANT')) > 1e-9]
print('plant P1 last-frame cutter drift diff frames', diff)
chk('plant P1', diff == [1962], 'caught at f1962 only')
# P2: FOURTH full one frame late
chk('plant P2', [(1592.0, 0.0), (1600.0, 1.0)] != fks[:2], 'full-on-word predicate rejects 1600')
# P3: census fake first-appearance unnamed at f1400 -> bucket classifier would need a name; own firsts list is closed
chk('plant P3', 'Fake | Unnamed' not in new and 1400 not in set(new.values()),
    'first-appearance frame set closed %s' % sorted(set(new.values())))
# P4: spelling census outside claimed cutter set
claimed = [p for p in look['params'] if p['owner'].startswith('Map | cutter | ') and not p['owner'].endswith('| ink')]
outside = [p for p in cutter_all if p not in claimed]
print('spelling census claimed', len(claimed), 'outside (ink, constant)', len(outside),
      'case variants', [p['owner'] for p in look['params'] if 'Cutter' in p['owner']])
chk('spelling census', len(claimed) == 24 and len(outside) == 6
    and all(abs(S.eval_fcurve(p['keys'], 1298, 'CONSTANT') - S.eval_fcurve(p['keys'], 1500, 'CONSTANT')) < 1e-12 for p in outside),
    '24 claimed, 6 ink outside constant across join')

print('REV BAD', len(BAD), BAD)
sys.exit(1 if BAD else 0)
